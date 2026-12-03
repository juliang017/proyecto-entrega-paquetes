"""Conversión y validación de los datos que llegan de los formularios.

Las usan los modelos antes de pasar los valores como parámetros de una
sentencia preparada. Si un dato no se puede interpretar, lanzan
``DatoInvalido`` con un mensaje para el usuario.
"""

import re
from decimal import Decimal, InvalidOperation

from ..errores import DatoInvalido


def texto(valor, maximo=None):
    """Quita espacios. Un texto vacío se devuelve como None (NULL en la base)."""
    valor = (valor or "").strip()
    if maximo:
        valor = valor[:maximo]
    return valor or None


def obligatorio(valor, nombre):
    """Como ``texto`` pero exige que venga algo."""
    valor = texto(valor)
    if valor is None:
        raise DatoInvalido(f"Falta el dato «{nombre}».")
    return valor


def mayusculas(valor):
    valor = texto(valor)
    return valor.upper() if valor else None


def entero(valor, nombre, minimo=None, maximo=None, opcional=False):
    """Convierte a entero. Acepta separadores de miles («12.000»)."""
    if opcional and texto(valor) is None:
        return None
    try:
        numero = int(str(valor).strip().replace(".", "").replace(",", ""))
    except (TypeError, ValueError):
        raise DatoInvalido(f"«{nombre}» debe ser un número entero.") from None
    if (minimo is not None and numero < minimo) or (maximo is not None and numero > maximo):
        raise DatoInvalido(f"«{nombre}» debe estar entre {minimo} y {maximo}.")
    return numero


def decimal(valor, nombre):
    try:
        numero = Decimal(str(valor).strip().replace(",", "."))
    except (InvalidOperation, AttributeError):
        numero = None
    if numero is None or not numero.is_finite():
        raise DatoInvalido(f"«{nombre}» debe ser un número.")
    return numero


def booleano(valor):
    """Casilla de formulario: marcada -> 1, sin marcar -> 0 (BOOLEAN es TINYINT)."""
    return 1 if valor else 0


def con_formato(valor, expresion, mensaje):
    """Valida un texto contra una expresión regular completa."""
    if valor is None or not re.fullmatch(expresion, valor):
        raise DatoInvalido(mensaje)
    return valor
