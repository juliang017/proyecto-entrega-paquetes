"""Inicio y selección del perfil de base de datos (requisitos 1 y 7)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..config import PERFILES
from ..errores import ErrorAplicacion
from ..modelos import sistema
from ..sesion import cambiar_perfil, obtener_bd

bp = Blueprint("inicio", __name__)


@bp.get("/")
def inicio():
    """Muestra con qué usuario y roles de MySQL está conectada la página.

    Si la base no responde, se muestra el aviso dentro de la misma página en
    lugar de una página de error, para que el resto del menú siga a la mano.
    """
    sesion_bd, error = None, None
    try:
        sesion_bd = sistema.sesion(obtener_bd())
    except ErrorAplicacion as excepcion:
        error = excepcion.mensaje
    return render_template("inicio.html", sesion_bd=sesion_bd, error=error)


@bp.post("/perfil")
def seleccionar_perfil():
    perfil = request.form.get("perfil", "")
    cambiar_perfil(perfil)
    flash(f"Ahora usa el perfil «{PERFILES[perfil]['nombre']}».", "exito")
    destino = request.form.get("volver") or url_for("inicio.inicio")
    # Solo se permite volver a rutas internas (evita redirecciones abiertas).
    if not destino.startswith("/") or destino.startswith("//"):
        destino = url_for("inicio.inicio")
    return redirect(destino)
