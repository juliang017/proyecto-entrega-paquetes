"""Empresas: INSERT, UPDATE y DELETE desde la página (requisito 8).

Esta tabla permite mostrar las tres violaciones que pide el requisito:

* UNIQUE: ``razon_social`` repetida (y PRIMARY KEY: NIT repetido).
* CHECK: ``empresa_nit_check`` exige el formato 999999999-9.
* Foránea: borrar una empresa con paquetes viola ``fk_paquete_empresa``.

Estas reglas las hace cumplir la base; la aplicación no las valida antes a
propósito, para que el mensaje traducido venga de la restricción real.
Cada función de escritura devuelve las filas afectadas que informa MySQL.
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

# correo y telefono de la empresa se borran por ON DELETE CASCADE.
SQL_ELIMINAR = """
    DELETE FROM empresa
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


def eliminar(bd, nit):
    return bd.ejecutar(SQL_ELIMINAR, (nit,))


def _limpiar(valor):
    """Quita espacios; un texto vacío se envía como NULL para que lo juzgue NOT NULL."""
    valor = (valor or "").strip()
    return valor or None
