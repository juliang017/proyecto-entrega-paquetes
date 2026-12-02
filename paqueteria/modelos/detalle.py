"""Pantallas de detalle (requisito 4): joins de tres o más tablas y LEFT JOIN.

* ``conductores_con_entregas`` (Consultas_5.sql, consulta 7): conductor ⋈
  persona ⟕ vehiculo ⟕ envio. Con LEFT JOIN, el conductor sin entregas
  aparece con 0 en vez de desaparecer.
* ``envios_de_conductor``: vehiculo ⋈ envio ⋈ ruta ⟕ paquete. Los envíos sin
  paquetes aparecen con 0 paquetes.
* ``envio`` y ``paquetes_de_envio``: el detalle de un envío con sus paquetes,
  destinatarios, empresas y direcciones.
"""

# ¿Cuántos envíos entregados tiene cada conductor, incluidos los que no tienen ninguno?
SQL_CONDUCTORES_CON_ENTREGAS = """
    SELECT c.num_licencia,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS conductor,
           c.estado,
           c.categoria_licencia,
           COUNT(DISTINCT v.placa) AS vehiculos,
           COUNT(e.id)             AS envios_entregados
    FROM conductor c
    INNER JOIN persona per ON per.num_documento = c.num_licencia
    LEFT JOIN vehiculo v   ON v.id_conductor = c.num_licencia
    LEFT JOIN envio e      ON e.vehiculo = v.placa AND e.estado = 'Entregado'
    GROUP BY c.num_licencia, per.primer_nombre, per.primer_apellido,
             c.estado, c.categoria_licencia
    ORDER BY envios_entregados ASC, c.num_licencia ASC
"""

SQL_CONDUCTOR = """
    SELECT c.num_licencia,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS conductor,
           c.estado,
           c.categoria_licencia
    FROM conductor c
    JOIN persona per ON per.num_documento = c.num_licencia
    WHERE c.num_licencia = %s
"""

SQL_ENVIOS_DE_CONDUCTOR = """
    SELECT e.id AS id_envio,
           e.fecha_solicitud,
           e.estado,
           e.costo,
           v.placa,
           r.id_ruta,
           r.localidad,
           COUNT(p.id)              AS paquetes,
           COALESCE(SUM(p.peso), 0) AS peso_total
    FROM vehiculo v
    INNER JOIN envio e ON e.vehiculo = v.placa
    INNER JOIN ruta r  ON r.id_ruta = e.id_ruta
    LEFT JOIN paquete p ON p.envio = e.id
    WHERE v.id_conductor = %s
    GROUP BY e.id, e.fecha_solicitud, e.estado, e.costo, v.placa, r.id_ruta, r.localidad
    ORDER BY e.fecha_solicitud DESC, e.id ASC
"""

SQL_ENVIO = """
    SELECT e.id AS id_envio,
           e.fecha_solicitud,
           e.fecha_recorrido,
           e.fecha_entrega,
           e.costo,
           e.estado,
           e.observacion,
           r.id_ruta,
           r.localidad,
           v.placa,
           v.tipo_vehiculo,
           tv.capacidad_vehiculo,
           c.num_licencia,
           CONCAT_WS(' ', pc.primer_nombre, pc.primer_apellido) AS conductor
    FROM envio e
    INNER JOIN ruta r          ON r.id_ruta = e.id_ruta
    INNER JOIN vehiculo v      ON v.placa = e.vehiculo
    INNER JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
    LEFT JOIN conductor c      ON c.num_licencia = v.id_conductor
    LEFT JOIN persona pc       ON pc.num_documento = c.num_licencia
    WHERE e.id = %s
"""

# Perfil de consulta: sin datos de contacto (rol_consulta no tiene SELECT
# sobre telefono ni correo).
SQL_PAQUETES_DE_ENVIO = """
    SELECT p.id AS id_paquete,
           p.descripcion,
           p.peso,
           p.es_fragil,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS destinatario,
           emp.razon_social AS empresa,
           d.agrupacion_edificio,
           d.unidad_privada,
           d.localidad
    FROM paquete p
    INNER JOIN persona per   ON per.num_documento = p.destinatario
    INNER JOIN empresa emp   ON emp.nit = p.empresa
    INNER JOIN direccion d   ON d.id = p.direccion
    WHERE p.envio = %s
    ORDER BY p.descripcion ASC, p.id ASC
"""

# Perfil de operación: además ve el teléfono principal del destinatario.
SQL_PAQUETES_DE_ENVIO_CON_CONTACTO = """
    SELECT p.id AS id_paquete,
           p.descripcion,
           p.peso,
           p.es_fragil,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS destinatario,
           emp.razon_social AS empresa,
           d.agrupacion_edificio,
           d.unidad_privada,
           d.localidad,
           t.telefono
    FROM paquete p
    INNER JOIN persona per   ON per.num_documento = p.destinatario
    INNER JOIN empresa emp   ON emp.nit = p.empresa
    INNER JOIN direccion d   ON d.id = p.direccion
    LEFT JOIN telefono t     ON t.id_persona = per.num_documento AND t.es_principal = TRUE
    WHERE p.envio = %s
    ORDER BY p.descripcion ASC, p.id ASC
"""


def conductores_con_entregas(bd):
    return bd.consultar(SQL_CONDUCTORES_CON_ENTREGAS)


def conductor(bd, num_licencia):
    return bd.consultar_uno(SQL_CONDUCTOR, (num_licencia,))


def envios_de_conductor(bd, num_licencia):
    return bd.consultar(SQL_ENVIOS_DE_CONDUCTOR, (num_licencia,))


def envio(bd, id_envio):
    return bd.consultar_uno(SQL_ENVIO, (id_envio,))


def paquetes_de_envio(bd, id_envio, con_contacto=False):
    """Paquetes del envío. ``con_contacto`` solo se usa con el perfil de operación."""
    sql = SQL_PAQUETES_DE_ENVIO_CON_CONTACTO if con_contacto else SQL_PAQUETES_DE_ENVIO
    return bd.consultar(sql, (id_envio,))
