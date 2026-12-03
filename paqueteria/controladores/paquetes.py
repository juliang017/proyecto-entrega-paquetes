"""Registrar un paquete sin envío (INSERT, requisito 8)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, paquete
from ..sesion import obtener_bd

bp = Blueprint("paquetes", __name__, url_prefix="/paquetes")

@bp.get("/nuevo")
def nuevo():
    return _mostrar_formulario({})

@bp.post("/nuevo")
def registrar():
    try:
        filas = paquete.insertar(obtener_bd(), request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        return _mostrar_formulario(request.form), 400
    flash(f"Paquete registrado sin envío. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("paquetes.nuevo"))

def _mostrar_formulario(formulario):
    bd = obtener_bd()
    return render_template(
        "paquetes/insertarPaquete.html",
        formulario=formulario,
        empresas=catalogos.empresas(bd),
        personas=catalogos.personas(bd),
        direcciones=catalogos.direcciones(bd),
    )
