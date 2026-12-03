"""Registrar un envío con sus paquetes: transacción (requisito 9).

El formulario trae los datos del envío y hasta ``MAX_PAQUETES`` filas de
paquetes. Las filas sin descripción ni peso se ignoran. La casilla
«forzar fallo» provoca un error a la mitad para demostrar el ROLLBACK.
"""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, envio
from ..sesion import obtener_bd

bp = Blueprint("envios", __name__, url_prefix="/envios")

@bp.get("/nuevo")
def nuevo():
    return _mostrar_formulario(formulario={})

@bp.post("/nuevo")
def registrar():
    formulario = request.form
    datos_envio = {
        "costo": formulario.get("costo"),
        "observacion": formulario.get("observacion"),
        "vehiculo": formulario.get("vehiculo"),
        "id_ruta": formulario.get("id_ruta"),
    }
    resultado = envio.registrar_envio(obtener_bd(), datos_envio,
                                      _ids(formulario.getlist("paquetes")))
    return _mostrar_formulario(formulario=formulario, resultado=resultado)

@bp.post("/asignar")
def asignar():
    resultado = envio.asignar_paquetes(obtener_bd(), request.form.get("id_envio", ""),
                                       _ids(request.form.getlist("paquetes_asignar")))
    return _mostrar_formulario(formulario={}, resultado=resultado)

def _ids(valores):
    """Ids sin repetir y con el largo de un UUID."""
    return list(dict.fromkeys(v.strip()[:36] for v in valores if v.strip()))


@bp.post("/<id_envio>/entrega")
def registrar_entrega(id_envio):
    """UPDATE del envío a «Entregado».

    El botón aparece también para el perfil de consulta (conductor): la página
    no lo bloquea y es MySQL quien rechaza el UPDATE, porque rol_conductor no
    tiene ese permiso (requisito 7).
    """
    try:
        filas = envio.registrar_entrega(obtener_bd(), id_envio)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        if filas:
            flash(f"Entrega registrada. Filas afectadas: {filas}.", "exito")
        else:
            flash("Filas afectadas: 0. Solo se registra la entrega de envíos "
                  "en estado Recogido o En tránsito.", "info")
    return redirect(_destino_seguro(request.form.get("volver")))


def _destino_seguro(destino):
    """Solo permite volver a rutas internas (evita redirecciones abiertas)."""
    if destino and destino.startswith("/") and not destino.startswith("//"):
        return destino
    return url_for("inicio.inicio")


def _mostrar_formulario(formulario, resultado=None):
    bd = obtener_bd()
    return render_template(
        "envios/nuevo.html",
        formulario=formulario,
        resultado=resultado,
        rutas=catalogos.rutas(bd),
        vehiculos=catalogos.vehiculos(bd),
        paquetes=envio.paquetes_sin_envio(bd),
        pendientes=envio.envios_pendientes(bd),
    )

