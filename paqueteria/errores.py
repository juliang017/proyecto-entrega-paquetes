"""Excepciones propias de la aplicación.

Todas llevan un ``mensaje`` pensado para el usuario del negocio. El detalle
técnico (código de MySQL, sentencia, traza) solo se escribe en el log del
servidor y nunca se muestra en la página.
"""


class ErrorAplicacion(Exception):
    """Base de los errores que la página sabe mostrar."""

    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.mensaje = mensaje


class BaseDatosNoDisponible(ErrorAplicacion):
    """La base está caída, dormida, o la conexión está mal configurada."""


class ErrorBaseDatos(ErrorAplicacion):
    """La base rechazó una sentencia (UNIQUE, CHECK, foránea, permisos...).

    ``tipo`` sirve para saber qué restricción falló sin leer el mensaje.
    """

    def __init__(self, mensaje, tipo="otro"):
        super().__init__(mensaje)
        self.tipo = tipo


class ReglaNegocioError(ErrorAplicacion):
    """Una regla del negocio que hace cumplir la aplicación, no el esquema."""


class DatoInvalido(ErrorAplicacion):
    """El formulario trae un dato que no se puede interpretar (p. ej. un peso con letras)."""


class FalloForzado(ErrorAplicacion):
    """Fallo provocado a propósito para demostrar el ROLLBACK (requisito 9)."""
