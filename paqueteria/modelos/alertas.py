"""Pantalla de alertas (requisito 5): NOT EXISTS y subconsultas.

* Empresas sin paquetes (Consultas_5.sql, consulta 8): NOT EXISTS.
* Envíos activos sin ningún paquete: NOT EXISTS. Un envío que se cobra o se
  entrega sin paquetes es un error de registro.
* Envíos más caros que el promedio de su ruta (Consultas_5.sql, consulta 9):
  subconsulta correlacionada.
"""

# ¿Qué empresas asociadas aún no han registrado ningún paquete?
SQL_EMPRESAS_SIN_PAQUETES = """
    SELECT emp.nit,
           emp.razon_social
    FROM empresa emp
    WHERE NOT EXISTS (
      SELECT 1
      FROM paquete p
      WHERE p.empresa = emp.nit
    )
    ORDER BY emp.razon_social ASC, emp.nit ASC
"""

# ¿Qué envíos no cancelados no tienen ningún paquete asociado?
SQL_ENVIOS_SIN_PAQUETES = """
    SELECT e.id AS id_envio,
           e.fecha_solicitud,
           e.estado,
           e.vehiculo,
           e.id_ruta,
           e.costo
    FROM envio e
    WHERE e.estado <> 'Cancelado'
      AND NOT EXISTS (
        SELECT 1
        FROM paquete p
        WHERE p.envio = e.id
      )
    ORDER BY e.fecha_solicitud DESC, e.id ASC
"""

# ¿Qué envíos costaron más que el promedio de los envíos de su misma ruta?
SQL_ENVIOS_SOBRE_PROMEDIO_RUTA = """
    SELECT e.id AS id_envio,
           e.id_ruta,
           e.costo,
           (SELECT ROUND(AVG(e3.costo), 0)
            FROM envio e3
            WHERE e3.id_ruta = e.id_ruta) AS promedio_ruta
    FROM envio e
    WHERE e.costo > (
      SELECT AVG(e2.costo)
      FROM envio e2
      WHERE e2.id_ruta = e.id_ruta
    )
    ORDER BY e.id_ruta ASC, e.costo DESC, e.id ASC
"""


def empresas_sin_paquetes(bd):
    return bd.consultar(SQL_EMPRESAS_SIN_PAQUETES)


def envios_sin_paquetes(bd):
    return bd.consultar(SQL_ENVIOS_SIN_PAQUETES)


def envios_sobre_promedio_ruta(bd):
    return bd.consultar(SQL_ENVIOS_SOBRE_PROMEDIO_RUTA)
