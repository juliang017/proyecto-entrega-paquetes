"""Pantalla de búsqueda (requisito 2).

Busca paquetes por el destinatario: número de documento exacto o parte del
nombre. El texto del usuario viaja como parámetro de una sentencia preparada.

ORDER BY con desempate: primero los envíos más recientes; si dos paquetes
tienen la misma fecha (por ejemplo, van en el mismo envío) se ordenan por
descripción y, si aún empatan, por el id del paquete, que es único. Así el
orden es siempre el mismo entre una consulta y otra.
"""

SQL_BUSCAR_PAQUETES = """
    SELECT p.id            AS id_paquete,
           p.descripcion,
           p.peso,
           per.num_documento,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS destinatario,
           emp.razon_social AS empresa,
           e.id            AS id_envio,
           e.estado,
           e.fecha_solicitud
    FROM paquete p
    JOIN persona per ON per.num_documento = p.destinatario
    JOIN empresa emp ON emp.nit = p.empresa
    LEFT JOIN envio e ON e.id = p.envio
    WHERE per.num_documento = %s
       OR CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) LIKE %s
    ORDER BY e.fecha_solicitud DESC, p.descripcion ASC, p.id ASC
"""

LONGITUD_MAXIMA = 100


def buscar_paquetes_por_destinatario(bd, texto):
    """Devuelve los paquetes cuyo destinatario coincide con ``texto``.

    El comodín ``%`` del LIKE se agrega aquí, en Python, al valor del
    parámetro; la sentencia no cambia.
    """
    texto = (texto or "").strip()[:LONGITUD_MAXIMA]
    if not texto:
        return []
    return bd.consultar(SQL_BUSCAR_PAQUETES, (texto, f"%{texto}%"))
