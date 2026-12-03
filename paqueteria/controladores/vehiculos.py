"""Vehículos: registrar, editar y cambiar de estado."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, vehiculo
from ..sesion import obtener_bd

bp = Blueprint("vehiculos", __name__, url_prefix="/vehiculos")


@bp.get("/")
def listar():
    return _mostrar_lista({})


@bp.post("/")
def crear():
    try:
        filas = vehiculo.insertar(obtener_bd(), request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_lista(request.form), 400
    flash(f"Vehículo registrado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("vehiculos.listar"))


@bp.post("/<placa>/estado")
def cambiar_estado(placa):
    try:
        filas = vehiculo.cambiar_estado(obtener_bd(), placa, request.form.get("estado"))
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        flash(f"Estado del vehículo actualizado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("vehiculos.listar"))


@bp.get("/<placa>/editar")
def editar(placa):
    registro = vehiculo.obtener(obtener_bd(), placa)
    if registro is None:
        abort(404)
    return _mostrar_edicion(registro)


@bp.post("/<placa>/editar")
def actualizar(placa):
    try:
        filas = vehiculo.actualizar(obtener_bd(), placa, request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_edicion({**request.form.to_dict(), "placa": placa}), 400
    flash(f"Vehículo actualizado. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("vehiculos.listar"))


def _catalogos(bd):
    return {
        "tipos": catalogos.tipos_vehiculo(bd),
        "marcas": catalogos.marcas_vehiculo(bd),
        "estados": catalogos.estados_vehiculo(bd),
        "conductores": catalogos.conductores(bd),
    }


def _mostrar_lista(formulario):
    bd = obtener_bd()
    return render_template("vehiculos/lista.html", vehiculos=vehiculo.listar(bd),
                           formulario=formulario, **_catalogos(bd))


def _mostrar_edicion(registro):
    bd = obtener_bd()
    return render_template("vehiculos/editar.html", vehiculo=registro, **_catalogos(bd))
