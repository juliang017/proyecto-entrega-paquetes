"""Formularios de empresas: INSERT y UPDATE (requisito 8).

Perfil de operación: la escritura la permite ``rol_admin``. No hay DELETE
porque ningún rol de vistas_esquema_5.sql lo concede sobre empresa. Los
mensajes de error vienen de ``traductor_errores``.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import contacto, empresa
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
    bd = obtener_bd()
    registro = empresa.obtener(bd, nit)
    if registro is None:
        abort(404)
    return render_template("empresas/editar.html", empresa=registro,
                           contactos=contacto.contactos(bd, "empresa", nit))


@bp.post("/<nit>/editar")
def actualizar(nit):
    try:
        filas = empresa.actualizar(obtener_bd(), nit, request.form.get("razon_social"))
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        registro = {"nit": nit, "razon_social": request.form.get("razon_social", "")}
        return render_template("empresas/editar.html", empresa=registro,
                               contactos=contacto.contactos(obtener_bd(), "empresa", nit)), 400
    flash(f"Empresa actualizada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("empresas.listar"))
