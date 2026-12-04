"""Traducción de errores de MySQL a mensajes del negocio (requisito 8).

La página nunca muestra el error técnico. Aquí se mira el código de error de
MySQL (``errno``) y el nombre de la restricción que falló, y se devuelve una
frase que entiende quien usa la aplicación.

Códigos de MySQL usados:

* 1062 ER_DUP_ENTRY ............ UNIQUE o PRIMARY KEY repetida
* 3819 ER_CHECK_CONSTRAINT_VIOLATED  CHECK
* 1451 ER_ROW_IS_REFERENCED_2 .. borrar/cambiar un padre que tiene hijos (foránea)
* 1452 ER_NO_REFERENCED_ROW_2 .. el hijo apunta a un padre que no existe (foránea)
* 1048 ER_BAD_NULL_ERROR ....... NOT NULL
* 1406 ER_DATA_TOO_LONG ........ el texto no cabe en la columna
* 1264 / 1366 .................. número fuera de rango o con formato inválido
* 1142 / 1143 / 1044 ........... el usuario no tiene permiso (lo rechaza la base)
* 1644 ER_SIGNAL_EXCEPTION ..... SIGNAL lanzado por un trigger del esquema
* 2003, 2005, 2006, 2013, 2055 . la base no responde o se cayó la conexión
"""

import re

from ..errores import BaseDatosNoDisponible, ErrorBaseDatos

CODIGOS_SIN_CONEXION = {2003, 2005, 2006, 2013, 2055}
CODIGOS_SIN_PERMISO = {1044, 1142, 1143, 1227, 1370}

# Mensajes por nombre de restricción CHECK (definidas en esquema_5.sql).
MENSAJES_CHECK = {
    "empresa_nit_check": (
        "El NIT no tiene el formato correcto. Debe ser de 9 dígitos, un guion "
        "y el dígito de verificación, por ejemplo 900123456-7."
    ),
    "envio_costo_check": "El costo del envío no puede ser negativo.",
    "paquete_peso_check": "El peso del paquete no puede ser negativo.",
    "envio_fecha_entrega_check": "La fecha de entrega no puede ser anterior a la fecha de solicitud.",
    "envio_fecha_recorrido_check": "La fecha de recorrido no puede ser anterior a la fecha de solicitud.",
    "envio_fecha_entrega_recorrido_check": "La fecha de entrega no puede ser anterior a la fecha de recorrido.",
    "chk_correo_exclusivo": "Un correo debe pertenecer a una persona o a una empresa, no a ambas.",
    "chk_telefono_exclusivo": "Un teléfono debe pertenecer a una persona o a una empresa, no a ambas.",
    "chk_capacidad_vehiculo": "La capacidad del vehículo debe ser mayor que cero.",
    "direccion_general_cuadrantes_distintos_check": (
        "El cuadrante de la vía y el del cruce no pueden ser el mismo."
    ),
}

# Mensajes para UNIQUE / PRIMARY KEY, por "tabla.indice".
MENSAJES_DUPLICADO = {
    "empresa.PRIMARY": "Ya existe una empresa registrada con ese NIT.",
    "empresa.razon_social": "Ya existe una empresa con esa razón social.",
    "persona.PRIMARY": "Ya existe una persona registrada con ese número de documento.",
    "telefono.telefono": "Ese número de teléfono ya está registrado.",
    "correo.PRIMARY": "Ese correo ya está registrado.",
    "paquete.PRIMARY": "El paquete ya existe.",
    "envio.PRIMARY": "El envío ya existe.",
    "vehiculo.PRIMARY": "Ya existe un vehículo con esa placa.",
    "conductor.PRIMARY": "Esa persona ya está registrada como conductor.",
    "horario_conductor.PRIMARY": "Otra jornada se registró al mismo tiempo. Intente de nuevo.",
    "dia_conductor.PRIMARY": "La jornada ya tiene ese día.",
    "direccion_general.PRIMARY": "Esa dirección ya está registrada.",
}

# Mensajes al borrar un padre que todavía tiene hijos (1451), por restricción.
MENSAJES_PADRE_CON_HIJOS = {
    "fk_paquete_empresa": "No se puede eliminar la empresa porque tiene paquetes registrados.",
    "fk_paquete_destinatario": "No se puede eliminar la persona porque es destinataria de paquetes.",
    "fk_conductor_persona": "No se puede eliminar la persona porque está registrada como conductor.",
    "fk_paquete_envio": "No se puede eliminar el envío porque tiene paquetes asociados.",
    "fk_paquete_direccion": "No se puede eliminar la dirección porque tiene paquetes asociados.",
}

# Mensajes cuando se apunta a un padre que no existe (1452), por restricción.
MENSAJES_PADRE_INEXISTENTE = {
    "fk_persona_tipo_documento": "El tipo de documento escogido no existe.",
    "fk_paquete_empresa": "La empresa escogida para el paquete no existe.",
    "fk_paquete_destinatario": "El destinatario no está registrado. Regístrelo primero en Personas.",
    "fk_paquete_direccion": "La dirección escogida para el paquete no existe.",
    "fk_paquete_envio": "El envío al que se asocia el paquete no existe.",
    "fk_envio_vehiculo": "El vehículo escogido no existe.",
    "fk_envio_ruta": "La ruta escogida no existe.",
    "fk_envio_estado": "El estado del envío no es válido.",
    "fk_conductor_persona": "La persona no está registrada. Regístrela primero en Personas.",
    "fk_conductor_estado": "El estado del conductor no es válido.",
    "fk_conductor_categoria": "La categoría de licencia no es válida.",
    "fk_horario_conductor": "El conductor de la jornada no existe.",
    "fk_dia_horario": "La jornada no existe.",
    "fk_vehiculo_tipo": "El tipo de vehículo no es válido.",
    "fk_vehiculo_marca": "La marca del vehículo no es válida.",
    "fk_vehiculo_conductor": "El conductor escogido no está registrado.",
    "fk_vehiculo_estado": "El estado del vehículo no es válido.",
    "fk_direccion_general_tipo_via": "El tipo de vía no es válido.",
    "fk_direccion_general_cuadrante_via": "El cuadrante de la vía no es válido.",
    "fk_direccion_general_cuadrante_cruce": "El cuadrante del cruce no es válido.",
    "fk_direccion_general_localidad": "La localidad no es válida.",
    "fk_direccion_general": "La dirección general escogida no existe.",
    "fk_direccion_agrupacion": "El edificio escogido no existe.",
    "fk_direccion_tipo_destino": "El tipo de destino no es válido.",
    "fk_direccion_localidad": "La localidad no es válida.",
    "fk_correo_persona": "La persona del correo no existe.",
    "fk_correo_empresa": "La empresa del correo no existe.",
    "fk_telefono_persona": "La persona del teléfono no existe.",
    "fk_telefono_empresa": "La empresa del teléfono no existe.",
}

_RE_CHECK = re.compile(r"[Cc]heck constraint '([^']+)'")
_RE_DUPLICADO = re.compile(r"for key '([^']+)'")
_RE_FORANEA = re.compile(r"CONSTRAINT `([^`]+)`")
_RE_COLUMNA = re.compile(r"[Cc]olumn '([^']+)'")


def traducir(error):
    """Convierte un ``mysql.connector.Error`` en una excepción de la aplicación.

    Devuelve (no lanza) una ``BaseDatosNoDisponible`` o una ``ErrorBaseDatos``
    con un mensaje apto para el usuario del negocio.
    """
    codigo = getattr(error, "errno", None)
    texto = getattr(error, "msg", "") or str(error)

    if codigo in CODIGOS_SIN_CONEXION or codigo is None or codigo == -1:
        return BaseDatosNoDisponible(
            "La base de datos no responde en este momento (puede estar apagada o "
            "dormida). Intente de nuevo en unos minutos."
        )

    if codigo in CODIGOS_SIN_PERMISO:
        return ErrorBaseDatos(
            "Su usuario no tiene permiso para realizar esta operación.",
            tipo="permiso",
        )

    if codigo == 1062:
        mensaje = _mensaje_duplicado(_buscar(_RE_DUPLICADO, texto))
        return ErrorBaseDatos(mensaje, tipo="unique")

    if codigo == 3819:
        restriccion = _buscar(_RE_CHECK, texto)
        mensaje = MENSAJES_CHECK.get(
            restriccion, "Uno de los datos no cumple las reglas del negocio."
        )
        return ErrorBaseDatos(mensaje, tipo="check")

    if codigo == 1451:
        restriccion = _buscar(_RE_FORANEA, texto)
        mensaje = MENSAJES_PADRE_CON_HIJOS.get(
            restriccion, "No se puede eliminar porque otros registros dependen de este."
        )
        return ErrorBaseDatos(mensaje, tipo="foranea")

    if codigo == 1452:
        restriccion = _buscar(_RE_FORANEA, texto)
        mensaje = MENSAJES_PADRE_INEXISTENTE.get(
            restriccion, "Uno de los datos hace referencia a un registro que no existe."
        )
        return ErrorBaseDatos(mensaje, tipo="foranea")

    if codigo == 1048:
        columna = _buscar(_RE_COLUMNA, texto)
        return ErrorBaseDatos(
            f"Falta un dato obligatorio ({_legible(columna)}).", tipo="not_null"
        )

    if codigo == 1406:
        columna = _buscar(_RE_COLUMNA, texto)
        return ErrorBaseDatos(
            f"El dato «{_legible(columna)}» es demasiado largo.", tipo="longitud"
        )

    if codigo in (1264, 1366, 1292):
        columna = _buscar(_RE_COLUMNA, texto)
        return ErrorBaseDatos(
            f"El valor de «{_legible(columna)}» no es válido.", tipo="formato"
        )

    if codigo == 1644:
        # Los triggers del esquema ya escriben su mensaje en español y en
        # términos del negocio (p. ej. "La localidad del paquete no coincide...").
        return ErrorBaseDatos(texto, tipo="trigger")

    if codigo == 1045:
        return BaseDatosNoDisponible(
            "La aplicación no pudo identificarse ante la base de datos. Revise el "
            "usuario y la contraseña configurados en el archivo .env."
        )

    if codigo == 1049:
        return BaseDatosNoDisponible(
            "La base de datos configurada no existe. Revise DB_NAME en el archivo .env."
        )

    return ErrorBaseDatos(
        "La base de datos no pudo completar la operación. Si el problema sigue, "
        "avise al administrador.",
        tipo="otro",
    )


def _buscar(expresion, texto):
    """Devuelve el primer grupo de la expresión, o cadena vacía."""
    coincidencia = expresion.search(texto or "")
    return coincidencia.group(1) if coincidencia else ""


def _mensaje_duplicado(indice):
    """Busca el mensaje del índice repetido.

    MySQL 8.0.19+ informa ``tabla.indice``; versiones anteriores solo
    ``indice``. En el segundo caso se busca por el sufijo.
    """
    generico = "Ya existe un registro con esos datos; no se permiten repetidos."
    if indice in MENSAJES_DUPLICADO:
        return MENSAJES_DUPLICADO[indice]
    if "." not in indice and indice != "PRIMARY":
        for clave, mensaje in MENSAJES_DUPLICADO.items():
            if clave.endswith("." + indice):
                return mensaje
    return generico


def _legible(columna):
    """Pasa ``primer_nombre`` a ``primer nombre`` para mostrarlo."""
    return columna.replace("_", " ") if columna else "campo"
