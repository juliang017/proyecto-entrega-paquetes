"""Correos y teléfonos de personas y empresas.

Las tablas ``correo`` y ``telefono`` sirven a los dos tipos de dueño: cada
fila tiene ``id_persona`` o ``nit_empresa`` (el CHECK ``chk_*_exclusivo``
exige uno solo). Por eso hay una sentencia para cada dueño; todas escritas a
mano y con parámetros.

Permisos (Scripts/vistas_esquema_5.sql): ``rol_administrador_operativo``
tiene SELECT, INSERT y UPDATE sobre correo y telefono. No hay DELETE: un
contacto se corrige editándolo, no se elimina.

Regla de la aplicación: cada dueño tiene a lo sumo un correo principal y un
teléfono principal. Al marcar uno como principal se desmarcan los demás en la
misma transacción.
"""

from ..errores import ReglaNegocioError
from .utilidades import con_formato, texto

TIPOS = ("persona", "empresa")

FORMATO_CORREO = r"[^@\s]+@[^@\s]+\.[^@\s]+"
FORMATO_TELEFONO = r"[0-9]{7,10}"

SQL = {
    "persona": {
        "correos": """
            SELECT correo, es_principal
            FROM correo
            WHERE id_persona = %s
            ORDER BY es_principal DESC, correo ASC
        """,
        "telefonos": """
            SELECT id, telefono, es_principal
            FROM telefono
            WHERE id_persona = %s
            ORDER BY es_principal DESC, telefono ASC
        """,
        "insertar_correo": """
            INSERT INTO correo (correo, id_persona, nit_empresa, es_principal)
            VALUES (%s, %s, NULL, %s)
        """,
        "insertar_telefono": """
            INSERT INTO telefono (telefono, id_persona, nit_empresa, es_principal)
            VALUES (%s, %s, NULL, %s)
        """,
        "editar_correo": """
            UPDATE correo SET correo = %s
            WHERE correo = %s AND id_persona = %s
        """,
        "editar_telefono": """
            UPDATE telefono SET telefono = %s
            WHERE id = %s AND id_persona = %s
        """,
        "desmarcar_correos": """
            UPDATE correo SET es_principal = FALSE
            WHERE id_persona = %s AND es_principal = TRUE
        """,
        "desmarcar_telefonos": """
            UPDATE telefono SET es_principal = FALSE
            WHERE id_persona = %s AND es_principal = TRUE
        """,
        "marcar_correo": """
            UPDATE correo SET es_principal = TRUE
            WHERE correo = %s AND id_persona = %s
        """,
        "marcar_telefono": """
            UPDATE telefono SET es_principal = TRUE
            WHERE id = %s AND id_persona = %s
        """,
    },
    "empresa": {
        "correos": """
            SELECT correo, es_principal
            FROM correo
            WHERE nit_empresa = %s
            ORDER BY es_principal DESC, correo ASC
        """,
        "telefonos": """
            SELECT id, telefono, es_principal
            FROM telefono
            WHERE nit_empresa = %s
            ORDER BY es_principal DESC, telefono ASC
        """,
        "insertar_correo": """
            INSERT INTO correo (correo, id_persona, nit_empresa, es_principal)
            VALUES (%s, NULL, %s, %s)
        """,
        "insertar_telefono": """
            INSERT INTO telefono (telefono, id_persona, nit_empresa, es_principal)
            VALUES (%s, NULL, %s, %s)
        """,
        "editar_correo": """
            UPDATE correo SET correo = %s
            WHERE correo = %s AND nit_empresa = %s
        """,
        "editar_telefono": """
            UPDATE telefono SET telefono = %s
            WHERE id = %s AND nit_empresa = %s
        """,
        "desmarcar_correos": """
            UPDATE correo SET es_principal = FALSE
            WHERE nit_empresa = %s AND es_principal = TRUE
        """,
        "desmarcar_telefonos": """
            UPDATE telefono SET es_principal = FALSE
            WHERE nit_empresa = %s AND es_principal = TRUE
        """,
        "marcar_correo": """
            UPDATE correo SET es_principal = TRUE
            WHERE correo = %s AND nit_empresa = %s
        """,
        "marcar_telefono": """
            UPDATE telefono SET es_principal = TRUE
            WHERE id = %s AND nit_empresa = %s
        """,
    },
}


def contactos(bd, tipo, dueno):
    sql = _sql(tipo)
    return {
        "correos": bd.consultar(sql["correos"], (dueno,)),
        "telefonos": bd.consultar(sql["telefonos"], (dueno,)),
    }


def agregar_correo(bd, tipo, dueno, correo, principal):
    return _agregar(bd, tipo, dueno, "correo", _correo(correo), principal)


def agregar_telefono(bd, tipo, dueno, telefono, principal):
    return _agregar(bd, tipo, dueno, "telefono", _telefono(telefono), principal)


def editar_correo(bd, tipo, dueno, actual, nuevo):
    return bd.ejecutar(_sql(tipo)["editar_correo"], (_correo(nuevo), actual, dueno))


def editar_telefono(bd, tipo, dueno, id_telefono, nuevo):
    return bd.ejecutar(_sql(tipo)["editar_telefono"], (_telefono(nuevo), id_telefono, dueno))


def marcar_principal(bd, tipo, dueno, clase, clave):
    """Deja ``clave`` (correo o id de teléfono) como el único principal del dueño."""
    sql = _sql(tipo)
    plural = "correos" if clase == "correo" else "telefonos"
    with bd.transaccion() as tx:
        tx.ejecutar(sql[f"desmarcar_{plural}"], (dueno,))
        filas = tx.ejecutar(sql[f"marcar_{clase}"], (clave, dueno))
        if filas == 0:
            raise ReglaNegocioError("El contacto no existe.")
    return filas


def _agregar(bd, tipo, dueno, clase, valor, principal):
    sql = _sql(tipo)
    plural = "correos" if clase == "correo" else "telefonos"
    with bd.transaccion() as tx:
        if principal:
            tx.ejecutar(sql[f"desmarcar_{plural}"], (dueno,))
        return tx.ejecutar(sql[f"insertar_{clase}"], (valor, dueno, 1 if principal else 0))


def _sql(tipo):
    if tipo not in TIPOS:
        raise ReglaNegocioError("Tipo de contacto no válido.")
    return SQL[tipo]


def _correo(valor):
    return con_formato(texto(valor, 320), FORMATO_CORREO, "El correo no tiene un formato válido.")


def _telefono(valor):
    valor = (texto(valor) or "").replace(" ", "").replace("-", "")
    return con_formato(valor, FORMATO_TELEFONO, "El teléfono debe tener entre 7 y 10 dígitos.")
