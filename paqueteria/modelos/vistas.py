"""Pantallas sobre vistas (requisito 6).

Estas consultas leen de las vistas de Scripts/vistas_esquema_5.sql, NO de las
tablas. Cada vista corresponde al permiso de un rol:

* ``v_coordinacion_envio`` y ``v_detalle_direccion_paquete``: ``rol_conductor``
  (perfil de consulta). Es lo único que ese rol puede leer.
* ``v_paquete``: ``rol_empresa`` (lo tiene el perfil de operación).
"""

# ---------------------------------------------------------------------- #
# v_coordinacion_envio (rol_conductor)
# ---------------------------------------------------------------------- #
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

# ---------------------------------------------------------------------- #
# v_detalle_direccion_paquete (rol_conductor)
# ---------------------------------------------------------------------- #
SQL_DIRECCIONES_DE_ENVIO = """
    SELECT id_paquete,
           id_envio,
           descripcion,
           es_fragil,
           observacion_paquete,
           observacion_envio,
           tipo_via,
           numero_via,
           letra_via,
           es_bis,
           cuadrante_via,
           numero_cruce,
           letra_cruce,
           cuadrante_cruce,
           numero_placa,
           agrupacion_edificio,
           tipo_destino,
           unidad_privada,
           localidad_destino
    FROM v_detalle_direccion_paquete
    WHERE id_envio = %s
    ORDER BY descripcion ASC, id_paquete ASC
"""

# ---------------------------------------------------------------------- #
# v_paquete (rol_empresa)
# ---------------------------------------------------------------------- #
SQL_PAQUETES_DE_EMPRESA = """
    SELECT nit_empresa,
           id_envio,
           id_paquete,
           descripcion,
           fecha_solicitud,
           fecha_recorrido,
           fecha_entrega,
           estado
    FROM v_paquete
    WHERE nit_empresa = %s
    ORDER BY fecha_solicitud DESC, descripcion ASC, id_paquete ASC
"""


def coordinacion(bd, placa=""):
    """Coordinación de envíos; si llega ``placa``, filtra por ella."""
    placa = (placa or "").strip().upper()[:6]
    if placa:
        return bd.consultar(SQL_COORDINACION_POR_PLACA, (placa,))
    return bd.consultar(SQL_COORDINACION)


def direcciones_de_envio(bd, id_envio):
    """Direcciones de entrega de los paquetes de un envío."""
    return bd.consultar(SQL_DIRECCIONES_DE_ENVIO, (id_envio,))


def paquetes_de_empresa(bd, nit):
    """Paquetes de una empresa con el estado de su envío."""
    return bd.consultar(SQL_PAQUETES_DE_EMPRESA, (nit,))
