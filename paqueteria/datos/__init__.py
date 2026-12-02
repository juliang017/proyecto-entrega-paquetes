"""Capa de datos: único lugar donde vive la conexión a MySQL.

* ``conexion``: abre/cierra conexiones y cursores, ejecuta sentencias preparadas.
* ``traductor_errores``: convierte errores técnicos en mensajes del negocio.

El SQL de cada pantalla está en ``paqueteria/modelos``, que usa esta capa.
"""

from .conexion import BaseDatos

__all__ = ["BaseDatos"]
