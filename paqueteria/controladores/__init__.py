"""Controladores (la C de MVC): blueprints de Flask.

Cada ruta: lee y valida lo que llega del navegador, llama a un modelo con la
capa de datos del perfil escogido (``obtener_bd()``) y escoge la plantilla.
Ningún controlador contiene SQL.
"""
