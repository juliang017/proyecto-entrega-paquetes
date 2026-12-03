"""Correos y teléfonos de personas y empresas.

Los formularios están en las páginas de edición de persona y de empresa
(plantilla ``_contactos.html``). Después de cada acción se vuelve a esa página.
"""

from flask import Blueprint, abort, flash, redirect, request, url_for

from ..errores import ErrorAplicacion
from ..modelos import contacto
from ..sesion import obtener_bd

bp = Blueprint("contactos", __name__, url_prefix="/contactos/<tipo>/<dueno>")


@bp.url_value_preprocessor
def validar_tipo(_endpoint, valores):
    if valores.get("tipo") not in contacto.TIPOS:
        abort(404)


@bp.post("/correos")
def agregar_correo(tipo, dueno):
    return _ejecutar(tipo, dueno, "Correo agregado", contacto.agregar_correo,
                     request.form.get("correo"), bool(request.form.get("es_principal")))


@bp.post("/telefonos")
def agregar_telefono(tipo, dueno):
    return _ejecutar(tipo, dueno, "Teléfono agregado", contacto.agregar_telefono,
                     request.form.get("telefono"), bool(request.form.get("es_principal")))


@bp.post("/correos/editar")
def editar_correo(tipo, dueno):
    return _ejecutar(tipo, dueno, "Correo actualizado", contacto.editar_correo,
                     request.form.get("actual", ""), request.form.get("correo"))


@bp.post("/telefonos/editar")
def editar_telefono(tipo, dueno):
    return _ejecutar(tipo, dueno, "Teléfono actualizado", contacto.editar_telefono,
                     request.form.get("id", ""), request.form.get("telefono"))


@bp.post("/principal")
def marcar_principal(tipo, dueno):
    clase = request.form.get("clase")
    if clase not in ("correo", "telefono"):
        abort(400)
    return _ejecutar(tipo, dueno, "Contacto principal actualizado", contacto.marcar_principal,
                     clase, request.form.get("clave", ""))


def _ejecutar(tipo, dueno, exito, funcion, *argumentos):
    try:
        filas = funcion(obtener_bd(), tipo, dueno, *argumentos)
    except ErrorAplicacion as error:
        flash(error.mensaje, "error")
    else:
        flash(f"{exito}. Filas afectadas: {filas}.", "exito")
    if tipo == "persona":
        return redirect(url_for("personas.editar", num_documento=dueno))
    return redirect(url_for("empresas.editar", nit=dueno))
