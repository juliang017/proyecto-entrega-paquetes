"""Conductores: registrar, editar y cambiar de estado.

El conductor es una persona ya registrada: ``conductor.num_licencia`` es
llave foránea a ``persona.num_documento`` (``fk_conductor_persona``).

Permisos (Scripts/vistas_esquema_5.sql): ``rol_admin`` tiene INSERT y UPDATE
sobre conductor; ``rol_administrador_operativo`` tiene UPDATE (estado). No
hay DELETE: un conductor que deja de trabajar se pasa a estado Inactivo.

Estados y categorías de licencia son catálogos: solo se leen para las listas.
"""

from .utilidades import obligatorio

SQL_LISTAR = """
    SELECT c.num_licencia,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS nombre,
           c.estado,
           c.categoria_licencia,
           (SELECT GROUP_CONCAT(v.placa ORDER BY v.placa SEPARATOR ', ')
            FROM vehiculo v
            WHERE v.id_conductor = c.num_licencia) AS vehiculos,
           (SELECT COUNT(*)
            FROM horario_conductor h
            WHERE h.id_conductor = c.num_licencia) AS jornadas
    FROM conductor c
    JOIN persona per ON per.num_documento = c.num_licencia
    ORDER BY per.primer_apellido ASC, per.primer_nombre ASC, c.num_licencia ASC
"""

SQL_OBTENER = """
    SELECT c.num_licencia,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS nombre,
           c.estado,
           c.categoria_licencia
    FROM conductor c
    JOIN persona per ON per.num_documento = c.num_licencia
    WHERE c.num_licencia = %s
"""

SQL_INSERTAR = """
    INSERT INTO conductor (num_licencia, estado, categoria_licencia)
    VALUES (%s, %s, %s)
"""

SQL_ACTUALIZAR = """
    UPDATE conductor
    SET estado = %s,
        categoria_licencia = %s
    WHERE num_licencia = %s
"""

SQL_CAMBIAR_ESTADO = """
    UPDATE conductor
    SET estado = %s
    WHERE num_licencia = %s
"""


def listar(bd):
    return bd.consultar(SQL_LISTAR)


def obtener(bd, num_licencia):
    return bd.consultar_uno(SQL_OBTENER, (num_licencia,))


def insertar(bd, datos):
    return bd.ejecutar(
        SQL_INSERTAR,
        (
            obligatorio(datos.get("num_licencia"), "persona"),
            obligatorio(datos.get("estado"), "estado"),
            obligatorio(datos.get("categoria_licencia"), "categoría de licencia"),
        ),
    )


def actualizar(bd, num_licencia, datos):
    return bd.ejecutar(
        SQL_ACTUALIZAR,
        (
            obligatorio(datos.get("estado"), "estado"),
            obligatorio(datos.get("categoria_licencia"), "categoría de licencia"),
            num_licencia,
        ),
    )


def cambiar_estado(bd, num_licencia, estado):
    return bd.ejecutar(SQL_CAMBIAR_ESTADO, (obligatorio(estado, "estado"), num_licencia))
