"""Empresas: INSERT y UPDATE desde la página (requisito 8).

Permisos (Scripts/vistas_esquema_5.sql): ``rol_admin`` tiene INSERT y UPDATE
sobre empresa; el SELECT (para listar y para el WHERE del UPDATE) lo da
``rol_administrador_operativo``. Ningún rol tiene DELETE sobre empresa, así
que la página no ofrece eliminar empresas.

Restricciones que se ven desde la página:

* CHECK: ``empresa_nit_check`` exige el formato 999999999-9.
* UNIQUE: ``razon_social`` repetida (y PRIMARY KEY: NIT repetido).

La aplicación no valida antes a propósito, para que el mensaje traducido
venga de la restricción real. Cada escritura devuelve las filas afectadas.
"""

SQL_LISTAR = """
    SELECT emp.nit,
           emp.razon_social,
           COUNT(p.id) AS paquetes
    FROM empresa emp
    LEFT JOIN paquete p ON p.empresa = emp.nit
    GROUP BY emp.nit, emp.razon_social
    ORDER BY emp.razon_social ASC, emp.nit ASC
"""

SQL_OBTENER = """
    SELECT nit, razon_social
    FROM empresa
    WHERE nit = %s
"""

SQL_INSERTAR = """
    INSERT INTO empresa (nit, razon_social)
    VALUES (%s, %s)
"""

SQL_ACTUALIZAR = """
    UPDATE empresa
    SET razon_social = %s
    WHERE nit = %s
"""


def listar(bd):
    return bd.consultar(SQL_LISTAR)


def obtener(bd, nit):
    return bd.consultar_uno(SQL_OBTENER, (nit,))


def insertar(bd, nit, razon_social):
    return bd.ejecutar(SQL_INSERTAR, (_limpiar(nit), _limpiar(razon_social)))


def actualizar(bd, nit, razon_social):
    return bd.ejecutar(SQL_ACTUALIZAR, (_limpiar(razon_social), nit))


def _limpiar(valor):
    """Quita espacios; un texto vacío se envía como NULL para que lo juzgue NOT NULL."""
    valor = (valor or "").strip()
    return valor or None
