"""Demostración de inyección SQL (requisito 10). NO es parte del producto.

Ejecuta la misma búsqueda de la pantalla de búsqueda
(``paqueteria/modelos/busqueda.py``) de dos maneras:

1. **Mal**: pegando el texto del usuario dentro de la sentencia.
   La entrada ``' OR '1'='1`` cambia el WHERE y devuelve todos los paquetes.
2. **Bien**: con sentencia preparada. El mismo texto viaja como dato y se
   busca literalmente; no devuelve nada.

Uso (desde la raíz del proyecto, con el .env configurado):

    python pruebas/demo_inyeccion_sql.py
    python pruebas/demo_inyeccion_sql.py "Apellido 1"

Se conecta con el usuario de operación (app_operacion), el mismo que usa la
pantalla de búsqueda: rol_conductor no puede leer las tablas paquete ni
persona. Solo ejecuta SELECT. La salida se puede pegar en el informe.
"""

import os
import sys

import mysql.connector

# Permite importar la configuración del proyecto al correr el archivo directo.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paqueteria.config import obtener_configuracion

ENTRADA_MALICIOSA = "' OR '1'='1"

COLUMNAS = """
    SELECT p.id AS id_paquete, p.descripcion, per.num_documento,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS destinatario
    FROM paquete p
    JOIN persona per ON per.num_documento = p.destinatario
    JOIN empresa emp ON emp.nit = p.empresa
    LEFT JOIN envio e ON e.id = p.envio
"""
ORDEN = " ORDER BY e.fecha_solicitud DESC, p.descripcion ASC, p.id ASC"


def busqueda_concatenada(conexion, texto):
    """MAL: el texto del usuario se vuelve parte de la sentencia."""
    sql = (
        COLUMNAS
        + " WHERE per.num_documento = '" + texto + "'"
        + " OR CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) LIKE '%" + texto + "%'"
        + ORDEN
    )
    cursor = conexion.cursor()
    try:
        cursor.execute(sql)
        return sql, cursor.fetchall()
    finally:
        cursor.close()


def busqueda_preparada(conexion, texto):
    """BIEN: el texto del usuario viaja como dato en una sentencia preparada."""
    sql = (
        COLUMNAS
        + " WHERE per.num_documento = %s"
        + " OR CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) LIKE %s"
        + ORDEN
    )
    cursor = conexion.cursor(prepared=True)
    try:
        cursor.execute(sql, (texto, f"%{texto}%"))
        return sql, cursor.fetchall()
    finally:
        cursor.close()


def imprimir(titulo, sql, filas, parametros=None):
    print("=" * 78)
    print(titulo)
    print("-" * 78)
    print("Sentencia enviada:")
    print(" ".join(sql.split()))
    if parametros is not None:
        print(f"Parámetros: {parametros!r}")
    print(f"\nFilas devueltas: {len(filas)}")
    for fila in filas[:5]:
        print("  ", tuple(v.decode() if isinstance(v, (bytes, bytearray)) else v for v in fila))
    if len(filas) > 5:
        print(f"   ... y {len(filas) - 5} más")
    print()


def main():
    texto = sys.argv[1] if len(sys.argv) > 1 else ENTRADA_MALICIOSA
    credenciales = obtener_configuracion().credenciales("operacion")
    if credenciales is None:
        sys.exit("Faltan DB_OPERACION_USER / DB_OPERACION_PASSWORD en el .env")

    conexion = mysql.connector.connect(
        host=credenciales.host,
        port=credenciales.puerto,
        database=credenciales.base,
        user=credenciales.usuario,
        password=credenciales.clave,
        connection_timeout=credenciales.tiempo_espera,
    )
    try:
        print(f"Entrada del usuario: {texto!r}\n")
        sql, filas = busqueda_concatenada(conexion, texto)
        imprimir("1) CONCATENADA (vulnerable)", sql, filas)

        sql, filas = busqueda_preparada(conexion, texto)
        imprimir("2) PREPARADA (segura)", sql, filas, (texto, f"%{texto}%"))
    finally:
        conexion.close()


if __name__ == "__main__":
    main()
