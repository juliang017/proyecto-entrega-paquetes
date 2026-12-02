"""Unión entre Flask y la capa de datos.

* El perfil (consulta u operación) se escoge en la página y se guarda en la
  sesión firmada de Flask. No hay inicio de sesión: el requisito 7 solo pide
  escoger el usuario.
* ``obtener_bd()`` entrega, para la petición en curso, un ``BaseDatos`` con
  las credenciales del perfil. La conexión se cierra al final de la petición
  en ``cerrar_bd`` (registrado en ``teardown_appcontext``).
* Protección CSRF mínima para los formularios POST.
"""

import hmac
import secrets

from flask import abort, g, request, session

from .config import PERFIL_POR_DEFECTO, PERFILES, obtener_configuracion
from .datos import BaseDatos

CLAVE_PERFIL = "perfil"
CLAVE_CSRF = "csrf"


def perfil_actual():
    perfil = session.get(CLAVE_PERFIL, PERFIL_POR_DEFECTO)
    return perfil if perfil in PERFILES else PERFIL_POR_DEFECTO


def cambiar_perfil(perfil):
    if perfil not in PERFILES:
        abort(400)
    session[CLAVE_PERFIL] = perfil
    # Al cambiar de usuario se cierra la conexión del usuario anterior.
    cerrar_bd()


def es_operacion():
    return perfil_actual() == "operacion"


def obtener_bd():
    """Capa de datos de la petición actual, con el usuario del perfil escogido."""
    if "bd" not in g:
        credenciales = obtener_configuracion().credenciales(perfil_actual())
        g.bd = BaseDatos(credenciales)
    return g.bd


def cerrar_bd(_excepcion=None):
    """Cierra la conexión de la petición (si se abrió)."""
    bd = g.pop("bd", None)
    if bd is not None:
        bd.cerrar()


def token_csrf():
    if CLAVE_CSRF not in session:
        session[CLAVE_CSRF] = secrets.token_urlsafe(32)
    return session[CLAVE_CSRF]


def verificar_csrf():
    """Rechaza los POST que no traen el token de la sesión."""
    if request.method != "POST":
        return
    enviado = request.form.get("_csrf", "")
    esperado = session.get(CLAVE_CSRF, "")
    if not esperado or not hmac.compare_digest(enviado, esperado):
        abort(400, description="El formulario expiró. Recargue la página e intente de nuevo.")
