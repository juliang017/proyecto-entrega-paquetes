"""Paquetes sin envío: la empresa registra el paquete y después se asigna a un envío.

Permiso (Scripts/vistas_esquema_5.sql): rol_empresa tiene INSERT solo sobre
descripcion, observacion, peso, es_fragil, empresa, destinatario y direccion.
El id lo genera MySQL (DEFAULT (UUID())) y envio queda en NULL.
"""

from decimal import Decimal, InvalidOperation

from ..errores import DatoInvalido

SQL_INSERTAR = """
    INSERT INTO paquete (descripcion, observacion, peso, es_fragil,
                         empresa, destinatario, direccion)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

def insertar(bd, datos):
    """Registra un paquete sin envío. Devuelve las filas afectadas."""
    return bd.ejecutar(
        SQL_INSERTAR,
        (
            _texto(datos.get("descripcion")),
            _texto(datos.get("observacion")),
            _decimal(datos.get("peso")),
            1 if datos.get("es_fragil") else 0,
            _texto(datos.get("empresa")),
            _texto(datos.get("destinatario")),
            _texto(datos.get("direccion")),
        ),
    )

def _texto(valor):
    valor = (valor or "").strip()
    return valor or None

def _decimal(valor):
    """Convierte el peso; un peso negativo lo rechaza el CHECK paquete_peso_check."""
    try:
        numero = Decimal(str(valor).strip().replace(",", "."))
    except (InvalidOperation, AttributeError):
        numero = None
    if numero is None or not numero.is_finite():
        raise DatoInvalido("El peso debe ser un número.")
    return numero
