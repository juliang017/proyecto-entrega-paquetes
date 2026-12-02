"""Modelos (la M de MVC).

Cada módulo agrupa las sentencias SQL de una parte del negocio, escritas a
mano y con marcadores ``%s`` para los datos del usuario. Las funciones reciben
un objeto ``BaseDatos`` (capa de datos) y devuelven listas de diccionarios o
números de filas afectadas. No saben nada de Flask ni de HTML.
"""
