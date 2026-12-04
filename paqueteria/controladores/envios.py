"""Envíos: registrar, asignar paquetes, seguimiento de estado y edición.

* Registrar envío (con o sin paquetes) y asignar paquetes a un envío
  pendiente: transacciones del requisito 9 (``modelos/envio.py``).
* Lista de envíos con los cambios de estado permitidos (TRANSICIONES).
* Editar un envío pendiente y quitarle paquetes.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, envio
from ..sesion import obtener_bd

bp = Blueprint("envios", __name__, url_prefix="/envios")

@bp.get("/")
def listar():
    """Envíos con sus acciones de seguimiento; se pueden filtrar por estado."""
    bd = obtener_bd()
    estado = request.args.get("estado", "")
    return render_template(
        "envios/lista.html",
        envios=envio.listar(bd, estado),
        estados=envio.estados(bd),
        estado=estado,
        acciones_de=envio.siguientes_estados,
    )


@bp.post("/<id_envio>/estado")
def cambiar_estado(id_envio):
    nuevo = request.form.get("estado", "")
    try:
        filas = envio.cambiar_estado(obtener_bd(), id_envio, nuevo)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        mensaje = f"Envío marcado como «{nuevo}». Filas afectadas: {filas['envio']}."
        if filas["paquete"]:
            mensaje += f" Se liberaron {filas['paquete']} paquete(s) para otro envío."
        flash(mensaje, "exito")
    return redirect(_destino_seguro(request.form.get("volver")))


@bp.get("/<id_envio>/editar")
def editar(id_envio):
    bd = obtener_bd()
    registro = envio.obtener_para_editar(bd, id_envio)
    if registro is None:
        abort(404)
    return _mostrar_edicion(bd, registro)


@bp.post("/<id_envio>/editar")
def actualizar(id_envio):
    bd = obtener_bd()
    try:
        filas = envio.editar(bd, id_envio, request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        registro = envio.obtener_para_editar(bd, id_envio)
        if registro is None:
            abort(404)
        return _mostrar_edicion(bd, {**registro, **request.form.to_dict()}), 400
    flash(f"Envío actualizado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("consultas.ver_envio", id_envio=id_envio))


@bp.post("/<id_envio>/paquetes/<id_paquete>/quitar")
def quitar_paquete(id_envio, id_paquete):
    try:
        filas = envio.quitar_paquete(obtener_bd(), id_envio, id_paquete)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        flash(f"Paquete retirado del envío. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("consultas.ver_envio", id_envio=id_envio))


def _mostrar_edicion(bd, registro):
    return render_template(
        "envios/editar.html",
        envio=registro,
        rutas=catalogos.rutas(bd),
        vehiculos=catalogos.vehiculos(bd),
    )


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

