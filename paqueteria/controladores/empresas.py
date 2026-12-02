"""Formularios de empresas: INSERT, UPDATE y DELETE (requisitos 7 y 8).

La página no bloquea al perfil de consulta: le deja enviar el formulario y es
MySQL quien lo rechaza (rol_consulta no tiene INSERT/UPDATE/DELETE). El
mensaje que se muestra viene de ``traductor_errores``.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import empresa
from ..sesion import obtener_bd

bp = Blueprint("empresas", __name__, url_prefix="/empresas")


@bp.get("/")
def listar():
    return render_template("empresas/lista.html", empresas=empresa.listar(obtener_bd()),
                           formulario={})


@bp.post("/")
def crear():
    formulario = request.form
    try:
        filas = empresa.insertar(obtener_bd(), formulario.get("nit"),
                                 formulario.get("razon_social"))
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        # Se vuelve a mostrar la lista con lo que el usuario escribió.
        return render_template("empresas/lista.html", empresas=empresa.listar(obtener_bd()),
                               formulario=formulario), 400
    flash(f"Empresa registrada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("empresas.listar"))


@bp.get("/<nit>/editar")
def editar(nit):
    registro = empresa.obtener(obtener_bd(), nit)
    if registro is None:
        abort(404)
    return render_template("empresas/editar.html", empresa=registro)


@bp.post("/<nit>/editar")
def actualizar(nit):
    try:
        filas = empresa.actualizar(obtener_bd(), nit, request.form.get("razon_social"))
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        registro = {"nit": nit, "razon_social": request.form.get("razon_social", "")}
        return render_template("empresas/editar.html", empresa=registro), 400
    flash(f"Empresa actualizada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("empresas.listar"))


@bp.post("/<nit>/eliminar")
def eliminar(nit):
    try:
        filas = empresa.eliminar(obtener_bd(), nit)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        flash(f"Empresa eliminada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("empresas.listar"))
