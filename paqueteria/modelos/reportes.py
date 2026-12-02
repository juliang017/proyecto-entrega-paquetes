"""Pantalla de reportes (requisito 3). Consultas tomadas de Scripts/Consultas_5.sql.

* Consulta 3: envíos y vehículos distintos por ruta (GROUP BY).
* Consulta 4: empresas con más de N paquetes pendientes (GROUP BY + HAVING).
  N lo escoge el usuario y viaja como parámetro.
* Consulta 5: porcentaje de envíos entregados. El denominador (total de
  envíos registrados) se devuelve aparte para escribirlo en la pantalla.
"""

# Consulta 3: ¿Cuántos envíos se han realizado por cada ruta y cuántos
# vehículos distintos las han cubierto?
SQL_ENVIOS_POR_RUTA = """
    SELECT e.id_ruta,
           r.localidad,
           COUNT(*)                  AS total_envios,
           COUNT(DISTINCT e.vehiculo) AS vehiculos_distintos
    FROM envio e
    JOIN ruta r ON r.id_ruta = e.id_ruta
    GROUP BY e.id_ruta, r.localidad
    ORDER BY total_envios DESC, e.id_ruta ASC
"""

# Consulta 4: ¿Qué empresas tienen más de N paquetes pendientes de envío?
SQL_EMPRESAS_CON_PENDIENTES = """
    SELECT emp.nit,
           emp.razon_social,
           COUNT(p.id) AS paquetes_pendientes
    FROM paquete p
    INNER JOIN envio e   ON e.id = p.envio
    INNER JOIN empresa emp ON emp.nit = p.empresa
    WHERE e.estado = 'Pendiente'
    GROUP BY emp.nit, emp.razon_social
    HAVING COUNT(p.id) > %s
    ORDER BY paquetes_pendientes DESC, emp.razon_social ASC
"""

# Consulta 5: ¿Qué porcentaje del total de envíos ya fueron entregados?
# Denominador: COUNT(*) de la tabla envio (todos los envíos, en cualquier estado).
SQL_PORCENTAJE_ENTREGADOS = """
    SELECT COUNT(*) AS total_envios,
           COUNT(CASE WHEN estado = 'Entregado' THEN 1 END) AS envios_entregados,
           ROUND(
             COUNT(CASE WHEN estado = 'Entregado' THEN 1 END) * 100.0
             / NULLIF(COUNT(*), 0), 2
           ) AS porcentaje_entregados
    FROM envio
"""


def envios_por_ruta(bd):
    return bd.consultar(SQL_ENVIOS_POR_RUTA)


def empresas_con_pendientes(bd, minimo):
    """Empresas con más de ``minimo`` paquetes en envíos pendientes."""
    return bd.consultar(SQL_EMPRESAS_CON_PENDIENTES, (minimo,))


def porcentaje_entregados(bd):
    """Devuelve total (denominador), entregados (numerador) y porcentaje."""
    return bd.consultar_uno(SQL_PORCENTAJE_ENTREGADOS)
