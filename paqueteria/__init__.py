"""Aplicación web de envío de paquetes (Bases de Datos 26140, entrega final).

Arquitectura MVC:

* Modelo (``paqueteria/modelos``): SQL escrito a mano, una función por consulta.
* Vista (``paqueteria/templates``): plantillas Jinja2 que solo muestran datos.
* Controlador (``paqueteria/controladores``): rutas de Flask que leen el
  formulario, llaman al modelo y escogen la vista.
* Capa de datos (``paqueteria/datos``): conexión, sentencias preparadas y
  traducción de errores. Es el único lugar que habla con MySQL.
"""

import logging

from flask import Flask, render_template

from .config import PERFILES, obtener_configuracion
from .errores import BaseDatosNoDisponible, ErrorBaseDatos
from .sesion import cerrar_bd, es_operacion, perfil_actual, token_csrf, verificar_csrf


def create_app():
    """Fábrica de la aplicación Flask."""
    configuracion = obtener_configuracion()

    app = Flask(__name__)
    app.config["SECRET_KEY"] = configuracion.clave_secreta
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    _registrar_controladores(app)
    _registrar_manejadores(app)
    _registrar_filtros(app)

    app.before_request(verificar_csrf)
    # Cierra la conexión de cada petición, haya salido bien o mal.
    app.teardown_appcontext(cerrar_bd)

    @app.context_processor
    def variables_globales():
        perfil = perfil_actual()
        return {
            "perfil": perfil,
            "perfiles": PERFILES,
            "es_operacion": es_operacion(),
            "csrf_token": token_csrf,
        }

    return app


def _registrar_controladores(app):
    from .controladores.conductores import bp as conductores_bp
    from .controladores.consultas import bp as consultas_bp
    from .controladores.contactos import bp as contactos_bp
    from .controladores.direcciones import bp as direcciones_bp
    from .controladores.empresas import bp as empresas_bp
    from .controladores.envios import bp as envios_bp
    from .controladores.inicio import bp as inicio_bp
    from .controladores.paquetes import bp as paquetes_bp
    from .controladores.personas import bp as personas_bp
    from .controladores.vehiculos import bp as vehiculos_bp
    from .controladores.vistas import bp as vistas_bp

    app.register_blueprint(inicio_bp)
    app.register_blueprint(consultas_bp)
    app.register_blueprint(vistas_bp)
    app.register_blueprint(empresas_bp)
    app.register_blueprint(personas_bp)
    app.register_blueprint(envios_bp)
    app.register_blueprint(paquetes_bp)
    app.register_blueprint(conductores_bp)
    app.register_blueprint(vehiculos_bp)
    app.register_blueprint(direcciones_bp)
    app.register_blueprint(contactos_bp)


def _registrar_manejadores(app):
    """Errores que se muestran como página, sin romper la aplicación."""

    @app.errorhandler(BaseDatosNoDisponible)
    def base_no_disponible(error):
        return render_template("error.html", titulo="Base de datos no disponible",
                               mensaje=error.mensaje), 503

    @app.errorhandler(ErrorBaseDatos)
    def error_base(error):
        codigo = 403 if error.tipo == "permiso" else 400
        return render_template("error.html", titulo="No se pudo completar la operación",
                               mensaje=error.mensaje), codigo

    @app.errorhandler(400)
    def peticion_invalida(error):
        return render_template("error.html", titulo="Petición no válida",
                               mensaje=getattr(error, "description", "")), 400

    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("error.html", titulo="No encontrado",
                               mensaje="La página o el registro que busca no existe."), 404

    @app.errorhandler(500)
    def error_interno(_error):
        return render_template("error.html", titulo="Error inesperado",
                               mensaje="Ocurrió un error inesperado. Intente de nuevo."), 500


def _registrar_filtros(app):
    """Filtros de Jinja para mostrar datos sin lógica en las plantillas."""

    @app.template_filter("moneda")
    def moneda(valor):
        if valor is None:
            return ""
        return "$" + f"{int(valor):,}".replace(",", ".")

    @app.template_filter("fecha")
    def fecha(valor):
        if not valor:
            return "—"
        return valor.strftime("%Y-%m-%d %H:%M") if hasattr(valor, "strftime") else str(valor)

    @app.template_filter("corto")
    def corto(identificador):
        """Los id son UUID; en tablas se muestran los primeros 8 caracteres."""
        return str(identificador)[:8] if identificador else "—"

    @app.template_filter("hora")
    def hora(valor):
        """Las columnas TIME llegan como timedelta; se muestran «HH:MM»."""
        if valor is None:
            return ""
        if hasattr(valor, "total_seconds"):
            minutos = int(valor.total_seconds()) // 60
            return f"{minutos // 60:02d}:{minutos % 60:02d}"
        return str(valor)[:5]

    @app.template_filter("si_no")
    def si_no(valor):
        return "Sí" if valor else "No"
