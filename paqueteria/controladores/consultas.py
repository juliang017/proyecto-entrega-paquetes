"""Pantallas de solo lectura: búsqueda, reportes, detalle, alertas y vista.

Requisitos 2, 3, 4, 5 y 6. Los errores de la base (incluida la base caída) los
atienden los manejadores registrados en ``paqueteria/__init__.py``.
"""

from flask import Blueprint, abort, render_template, request

from ..modelos import alertas, busqueda, coordinacion, detalle, reportes
from ..sesion import es_operacion, obtener_bd

bp = Blueprint("consultas", __name__)


@bp.get("/busqueda")
def buscar():
    """Requisito 2: WHERE con el texto del usuario y ORDER BY con desempate."""
    texto = request.args.get("q", "").strip()
    resultados = busqueda.buscar_paquetes_por_destinatario(obtener_bd(), texto) if texto else None
    return render_template("busqueda.html", texto=texto, resultados=resultados)


@bp.get("/reportes")
def ver_reportes():
    """Requisito 3: GROUP BY, HAVING y porcentaje con su denominador."""
    minimo = _entero_en_rango(request.args.get("minimo"), por_defecto=1, menor=0, mayor=1000)
    bd = obtener_bd()
    return render_template(
        "reportes.html",
        por_ruta=reportes.envios_por_ruta(bd),
        minimo=minimo,
        con_pendientes=reportes.empresas_con_pendientes(bd, minimo),
        entregados=reportes.porcentaje_entregados(bd),
    )


@bp.get("/detalle")
def ver_conductores():
    """Requisito 4: join de 4 tablas con LEFT JOIN; aparecen los conductores en 0."""
    return render_template(
        "detalle_conductores.html",
        conductores=detalle.conductores_con_entregas(obtener_bd()),
    )


@bp.get("/detalle/conductores/<num_licencia>")
def ver_conductor(num_licencia):
    bd = obtener_bd()
    conductor = detalle.conductor(bd, num_licencia)
    if conductor is None:
        abort(404)
    return render_template(
        "detalle_conductor.html",
        conductor=conductor,
        envios=detalle.envios_de_conductor(bd, num_licencia),
    )


@bp.get("/envios/<id_envio>")
def ver_envio(id_envio):
    """Detalle de un envío. El perfil de operación ve además el teléfono."""
    bd = obtener_bd()
    envio = detalle.envio(bd, id_envio)
    if envio is None:
        abort(404)
    paquetes = detalle.paquetes_de_envio(bd, id_envio, con_contacto=es_operacion())
    return render_template("detalle_envio.html", envio=envio, paquetes=paquetes)


@bp.get("/alertas")
def ver_alertas():
    """Requisito 5: NOT EXISTS y subconsulta correlacionada."""
    bd = obtener_bd()
    return render_template(
        "alertas.html",
        empresas_sin_paquetes=alertas.empresas_sin_paquetes(bd),
        envios_sin_paquetes=alertas.envios_sin_paquetes(bd),
        sobre_promedio=alertas.envios_sobre_promedio_ruta(bd),
    )


@bp.get("/coordinacion")
def ver_coordinacion():
    """Requisito 6: la pantalla lee de la vista v_coordinacion_envio."""
    placa = request.args.get("placa", "").strip()
    return render_template(
        "coordinacion.html",
        placa=placa,
        vista=coordinacion.NOMBRE_VISTA,
        filas=coordinacion.listar(obtener_bd(), placa),
    )


def _entero_en_rango(valor, por_defecto, menor, mayor):
    """Convierte el parámetro a entero; si no sirve, usa el valor por defecto."""
    try:
        numero = int(valor)
    except (TypeError, ValueError):
        return por_defecto
    return min(max(numero, menor), mayor)
