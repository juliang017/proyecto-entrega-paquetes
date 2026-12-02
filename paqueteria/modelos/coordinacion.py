"""Pantalla sobre una vista (requisito 6).

Esta pantalla lee de la vista ``v_coordinacion_envio`` (definida en
Scripts/vistas_esquema_5.sql), NO de las tablas envio, vehiculo, conductor y
ruta. La vista ya resuelve los LEFT JOIN; aquí solo se filtra y ordena.
"""

NOMBRE_VISTA = "v_coordinacion_envio"

SQL_COORDINACION = """
    SELECT id_envio,
           fecha_solicitud,
           fecha_recorrido,
           fecha_entrega,
           estado_envio,
           placa,
           tipo_vehiculo,
           estado_vehiculo,
           licencia_conductor,
           localidad
    FROM v_coordinacion_envio
    ORDER BY fecha_solicitud DESC, id_envio ASC
"""

SQL_COORDINACION_POR_PLACA = """
    SELECT id_envio,
           fecha_solicitud,
           fecha_recorrido,
           fecha_entrega,
           estado_envio,
           placa,
           tipo_vehiculo,
           estado_vehiculo,
           licencia_conductor,
           localidad
    FROM v_coordinacion_envio
    WHERE placa = %s
    ORDER BY fecha_solicitud DESC, id_envio ASC
"""


def listar(bd, placa=""):
    """Lista la coordinación de envíos; si llega ``placa``, filtra por ella."""
    placa = (placa or "").strip().upper()[:6]
    if placa:
        return bd.consultar(SQL_COORDINACION_POR_PLACA, (placa,))
    return bd.consultar(SQL_COORDINACION)
