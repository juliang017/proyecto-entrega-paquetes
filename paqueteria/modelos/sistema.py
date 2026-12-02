"""Información de la sesión de base de datos, para la página de inicio.

Muestra con qué usuario y qué roles está conectada la aplicación. Sirve para
demostrar el requisito 7: el perfil escogido en la página cambia el usuario de
MySQL y, con él, los roles activos.
"""

SQL_SESION = """
    SELECT CURRENT_USER() AS usuario,
           CURRENT_ROLE() AS roles,
           DATABASE()     AS base,
           VERSION()      AS version
"""


def sesion(bd):
    return bd.consultar_uno(SQL_SESION)
