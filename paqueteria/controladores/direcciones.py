"""Direcciones: dirección general (la vía) y sus unidades.

Flujo de la pantalla:

1. Lista de direcciones generales, con formulario para registrar una nueva.
2. Al abrir una dirección general: se edita y se le agregan unidades
   (edificio, tipo de destino y unidad privada).
3. Cada unidad se puede editar o mover a otra dirección general.

Las reglas de localidad están en ``paqueteria/modelos/direccion.py``.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, direccion
from ..sesion import obtener_bd

bp = Blueprint("direcciones", __name__, url_prefix="/direcciones")


@bp.get("/")
def listar():
    return _mostrar_lista({})


@bp.post("/")
def crear():
    try:
        abreviatura, filas = direccion.insertar_general(obtener_bd(), request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_lista(request.form), 400
    flash(f"Dirección {abreviatura} registrada. Filas afectadas: {filas}. "
          "Ahora agréguele sus unidades.", "exito")
    return redirect(url_for("direcciones.ver", abreviatura=abreviatura))


@bp.get("/general/<abreviatura>")
def ver(abreviatura):
    return _mostrar_general(abreviatura, formulario_general=None, formulario_unidad={})


@bp.post("/general/<abreviatura>/editar")
def actualizar(abreviatura):
    try:
        filas = direccion.actualizar_general(obtener_bd(), abreviatura, request.form)
    except ErrorAplicacion as error:
        flash(f"{error.mensaje} No se guardó ningún cambio.", "error")
        return _mostrar_general(abreviatura, formulario_general=request.form,
                                formulario_unidad={}), 400
    mensaje = f"Dirección actualizada. Filas afectadas: {filas['direccion_general']}."
    if filas["direccion"]:
        mensaje += f" Se actualizó la localidad de {filas['direccion']} unidad(es)."
    flash(mensaje, "exito")
    return redirect(url_for("direcciones.ver", abreviatura=abreviatura))


@bp.post("/general/<abreviatura>/unidades")
def crear_unidad(abreviatura):
    try:
        filas = direccion.insertar_unidad(obtener_bd(), abreviatura, request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_general(abreviatura, formulario_general=None,
                                formulario_unidad=request.form), 400
    flash(f"Unidad registrada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("direcciones.ver", abreviatura=abreviatura))


@bp.get("/unidad/<id_unidad>/editar")
def editar_unidad(id_unidad):
    unidad = direccion.obtener_unidad(obtener_bd(), id_unidad)
    if unidad is None:
        abort(404)
    return _mostrar_unidad(unidad)


@bp.post("/unidad/<id_unidad>/editar")
def actualizar_unidad(id_unidad):
    try:
        filas = direccion.actualizar_unidad(obtener_bd(), id_unidad, request.form)
    except ErrorAplicacion as error:
        flash(f"{error.mensaje} No se guardó ningún cambio.", "error")
        return _mostrar_unidad({**request.form.to_dict(), "id": id_unidad}), 400
    flash(f"Unidad actualizada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("direcciones.ver", abreviatura=request.form.get("direccion")))


def _catalogos_general(bd):
    return {
        "tipos_via": catalogos.tipos_via(bd),
        "cuadrantes": catalogos.cuadrantes(bd),
        "localidades": catalogos.localidades(bd),
    }


def _catalogos_unidad(bd):
    return {
        "edificios": catalogos.edificios(bd),
        "tipos_destino": catalogos.tipos_destino(bd),
    }


def _mostrar_lista(formulario):
    bd = obtener_bd()
    localidad = request.args.get("localidad", "")
    return render_template(
        "direcciones/lista.html",
        generales=direccion.listar_generales(bd, localidad),
        localidad=localidad,
        formulario=formulario,
        **_catalogos_general(bd),
    )


def _mostrar_general(abreviatura, formulario_general, formulario_unidad):
    bd = obtener_bd()
    general = direccion.obtener_general(bd, abreviatura)
    if general is None:
        abort(404)
    return render_template(
        "direcciones/general.html",
        general=general,
        # Si hubo un error se vuelve a mostrar lo que escribió el usuario.
        datos=formulario_general or general,
        unidades=direccion.unidades(bd, abreviatura),
        formulario_unidad=formulario_unidad,
        **_catalogos_general(bd),
        **_catalogos_unidad(bd),
    )


def _mostrar_unidad(unidad):
    bd = obtener_bd()
    return render_template(
        "direcciones/unidad.html",
        unidad=unidad,
        generales=direccion.listar_generales(bd),
        **_catalogos_unidad(bd),
    )
