"""Formularios de personas (destinatarios): INSERT, UPDATE y DELETE (requisito 8).

Perfil de operación (rol_administrador_operativo). Si el perfil de consulta
entra por la URL, la base rechaza hasta la lectura de la tabla persona.

El tipo de documento se ofrece en una lista leída de la tabla
``tipo_documento`` solo porque el formulario la necesita; ese catálogo no
tiene pantalla propia.
"""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import catalogos, contacto, persona
from ..sesion import obtener_bd

bp = Blueprint("personas", __name__, url_prefix="/personas")


@bp.get("/")
def listar():
    return _mostrar_lista({})


@bp.post("/")
def crear():
    try:
        filas = persona.insertar(obtener_bd(), request.form)
    except ErrorAplicacion as error:
        flash(f"{error.mensaje} No se guardó ningún dato.", "error")
        return _mostrar_lista(request.form), 400
    flash(
        "Persona registrada. Filas afectadas: "
        f"persona {filas['persona']}, correo {filas['correo']}, teléfono {filas['telefono']}.",
        "exito",
    )
    return redirect(url_for("personas.listar"))


@bp.get("/<num_documento>/editar")
def editar(num_documento):
    bd = obtener_bd()
    registro = persona.obtener(bd, num_documento)
    if registro is None:
        abort(404)
    return render_template("personas/editar.html", persona=registro,
                           tipos_documento=catalogos.tipos_documento(bd),
                           contactos=contacto.contactos(bd, "persona", num_documento))


@bp.post("/<num_documento>/editar")
def actualizar(num_documento):
    bd = obtener_bd()
    try:
        filas = persona.actualizar(bd, num_documento, request.form)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
        registro = {**request.form.to_dict(), "num_documento": num_documento}
        return render_template("personas/editar.html", persona=registro,
                               tipos_documento=catalogos.tipos_documento(bd),
                               contactos=contacto.contactos(bd, "persona", num_documento)), 400
    flash(f"Persona actualizada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("personas.listar"))


@bp.post("/<num_documento>/eliminar")
def eliminar(num_documento):
    try:
        filas = persona.eliminar(obtener_bd(), num_documento)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        flash(f"Persona eliminada. Filas afectadas: {filas}.", "exito")
    return redirect(url_for("personas.listar"))


def _mostrar_lista(formulario):
    bd = obtener_bd()
    return render_template(
        "personas/lista.html",
        personas=persona.listar(bd),
        tipos_documento=catalogos.tipos_documento(bd),
        formulario=formulario,
    )
