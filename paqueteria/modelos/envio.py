"""Registrar un envío con sus paquetes: la transacción del requisito 9.

La operación toca dos tablas, ``envio`` y ``paquete``, y no puede quedar a
medias: o quedan el envío y todos sus paquetes, o no queda nada.

Permisos (Scripts/vistas_esquema_5.sql): el INSERT en ``envio`` lo da
``rol_administrador_operativo`` y el INSERT en ``paquete`` lo da
``rol_empresa``; el usuario de operación tiene ambos roles.

Pasos dentro de una sola transacción:

1. Regla del negocio que el esquema no alcanza a vigilar (la hace cumplir la
   aplicación, ver ``validar_regla_vehiculo``).
2. INSERT del envío.
3. INSERT de cada paquete. El trigger ``trg_validar_paquete_envio_insert`` del
   esquema puede rechazar un paquete (localidad distinta a la de la ruta o
   peso total mayor a la capacidad del vehículo).
4. COMMIT. Si cualquier paso falla, ROLLBACK.

Para la demostración se puede **forzar un fallo a la mitad**: después de
insertar el envío y el primer paquete se lanza ``FalloForzado``. Los conteos
de ``envio`` y ``paquete`` antes y después muestran que no quedó nada.
"""

import uuid
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from ..errores import DatoInvalido, ErrorAplicacion, FalloForzado, ReglaNegocioError

# Regla del negocio (sección B del Avance 2, implementada en la aplicación):
# un envío solo se puede programar en un vehículo que esté en uno de estos
# estados y cuyo conductor esté Activo. El esquema no lo puede exigir con un
# CHECK porque depende de datos de otras tablas (vehiculo y conductor).
ESTADOS_VEHICULO_PERMITIDOS = ("Disponible", "En ruta", "Reservado")
ESTADO_CONDUCTOR_REQUERIDO = "Activo"
ESTADO_INICIAL_ENVIO = "Pendiente"

SQL_CONTEOS = """
    SELECT (SELECT COUNT(*) FROM envio)   AS envios,
           (SELECT COUNT(*) FROM paquete) AS paquetes
"""

SQL_VEHICULO_Y_CONDUCTOR = """
    SELECT v.placa,
           v.estado  AS estado_vehiculo,
           c.num_licencia,
           c.estado  AS estado_conductor
    FROM vehiculo v
    LEFT JOIN conductor c ON c.num_licencia = v.id_conductor
    WHERE v.placa = %s
"""

SQL_INSERTAR_ENVIO = """
    INSERT INTO envio (id, fecha_solicitud, costo, observacion, estado, vehiculo, id_ruta)
    VALUES (%s, NOW(), %s, %s, %s, %s, %s)
"""

# Registrar la entrega de un envío (UPDATE, requisitos 7 y 8). Solo cambia
# envíos recogidos o en tránsito; los demás dan 0 filas afectadas.
# rol_administrador_operativo tiene UPDATE sobre envio; rol_conductor no
# (ver el comentario en vistas_esquema_5.sql), así que la base lo rechaza.
SQL_REGISTRAR_ENTREGA = """
    UPDATE envio
    SET estado = 'Entregado',
        fecha_entrega = NOW()
    WHERE id = %s
      AND estado IN ('Recogido', 'En tránsito')
"""

SQL_INSERTAR_PAQUETE = """
    INSERT INTO paquete (id, descripcion, observacion, peso, es_fragil,
                         empresa, destinatario, direccion, envio)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
"""


@dataclass
class ResultadoTransaccion:
    """Lo que la pantalla muestra después de intentar la transacción."""

    exito: bool = False
    mensaje: str = ""
    id_envio: str = ""
    pasos: list = field(default_factory=list)
    conteo_antes: dict = field(default_factory=dict)
    conteo_despues: dict = field(default_factory=dict)
    estado_final: str = ""

    def paso(self, descripcion, ok=True):
        self.pasos.append({"descripcion": descripcion, "ok": ok})


def registrar_entrega(bd, id_envio):
    """Marca el envío como entregado. Devuelve las filas afectadas (0 o 1)."""
    return bd.ejecutar(SQL_REGISTRAR_ENTREGA, (id_envio,))


def conteos(bd):
    """Filas actuales de envio y paquete (para comparar antes y después)."""
    return bd.consultar_uno(SQL_CONTEOS)


def validar_regla_vehiculo(tx, placa):
    """Regla del negocio implementada en la aplicación.

    Lanza ``ReglaNegocioError`` si el vehículo no existe, está en un estado no
    permitido (Mantenimiento, Inactivo) o su conductor no está Activo.
    Devuelve la fila consultada para describir el paso.
    """
    fila = tx.consultar_uno(SQL_VEHICULO_Y_CONDUCTOR, (placa,))
    if fila is None:
        raise ReglaNegocioError("El vehículo escogido no existe.")
    if fila["estado_vehiculo"] not in ESTADOS_VEHICULO_PERMITIDOS:
        raise ReglaNegocioError(
            f"El vehículo {placa} está en estado «{fila['estado_vehiculo']}». Solo se "
            f"programan envíos en vehículos {', '.join(ESTADOS_VEHICULO_PERMITIDOS)}."
        )
    if fila["estado_conductor"] != ESTADO_CONDUCTOR_REQUERIDO:
        estado = fila["estado_conductor"] or "sin conductor"
        raise ReglaNegocioError(
            f"El conductor del vehículo {placa} está «{estado}». Solo se programan "
            "envíos con conductor Activo."
        )
    return fila


def registrar_envio_con_paquetes(bd, envio, paquetes, forzar_fallo=False):
    """Ejecuta la transacción y devuelve un ``ResultadoTransaccion``.

    ``envio``: dict con ``costo``, ``observacion``, ``vehiculo``, ``id_ruta``.
    ``paquetes``: lista de dicts con ``descripcion``, ``observacion``, ``peso``,
    ``es_fragil``, ``empresa``, ``destinatario``, ``direccion``.
    """
    resultado = ResultadoTransaccion()
    resultado.conteo_antes = conteos(bd)

    try:
        costo = _entero(envio.get("costo"), "costo")
        paquetes_limpios = [_paquete_limpio(p, i + 1) for i, p in enumerate(paquetes)]
        if not paquetes_limpios:
            # Parte de la regla: un envío sin paquetes no tiene sentido.
            raise ReglaNegocioError("Un envío debe llevar al menos un paquete.")

        id_envio = str(uuid.uuid4())
        with bd.transaccion() as tx:
            resultado.paso("START TRANSACTION")

            fila = validar_regla_vehiculo(tx, envio.get("vehiculo"))
            resultado.paso(
                f"Regla del negocio (aplicación): vehículo {fila['placa']} "
                f"«{fila['estado_vehiculo']}», conductor «{fila['estado_conductor']}»"
            )

            filas = tx.ejecutar(
                SQL_INSERTAR_ENVIO,
                (
                    id_envio,
                    costo,
                    _texto(envio.get("observacion")),
                    ESTADO_INICIAL_ENVIO,
                    envio.get("vehiculo"),
                    envio.get("id_ruta"),
                ),
            )
            resultado.paso(f"INSERT INTO envio → {filas} fila(s) afectada(s)")

            for numero, paquete in enumerate(paquetes_limpios, start=1):
                filas = tx.ejecutar(
                    SQL_INSERTAR_PAQUETE,
                    (
                        str(uuid.uuid4()),
                        paquete["descripcion"],
                        paquete["observacion"],
                        paquete["peso"],
                        paquete["es_fragil"],
                        paquete["empresa"],
                        paquete["destinatario"],
                        paquete["direccion"],
                        id_envio,
                    ),
                )
                resultado.paso(
                    f"INSERT INTO paquete (paquete {numero}) → {filas} fila(s) afectada(s)"
                )

                if forzar_fallo and numero == 1:
                    raise FalloForzado(
                        "Fallo forzado a la mitad de la transacción (después del envío "
                        "y del primer paquete), para demostrar el ROLLBACK."
                    )

        resultado.paso("COMMIT")
        resultado.exito = True
        resultado.id_envio = id_envio
        resultado.estado_final = "COMMIT"
        resultado.mensaje = (
            f"Envío registrado con {len(paquetes_limpios)} paquete(s). "
            "La transacción terminó con COMMIT."
        )
    except ErrorAplicacion as error:
        # transaccion() ya hizo ROLLBACK si el error ocurrió dentro del bloque.
        en_transaccion = any(p["descripcion"] == "START TRANSACTION" for p in resultado.pasos)
        resultado.paso(f"Error: {error.mensaje}", ok=False)
        if en_transaccion:
            resultado.paso("ROLLBACK: se deshizo todo lo insertado en esta transacción")
            resultado.estado_final = "ROLLBACK"
        else:
            resultado.estado_final = "Sin transacción (los datos no pasaron la validación)"
        resultado.mensaje = error.mensaje

    resultado.conteo_despues = conteos(bd)
    return resultado


# ---------------------------------------------------------------------- #
# Conversión de los datos del formulario
# ---------------------------------------------------------------------- #
def _paquete_limpio(paquete, numero):
    return {
        "descripcion": _texto(paquete.get("descripcion")),
        "observacion": _texto(paquete.get("observacion")),
        "peso": _decimal(paquete.get("peso"), f"peso del paquete {numero}"),
        # BOOLEAN en MySQL es TINYINT(1): se envía 1 o 0.
        "es_fragil": 1 if paquete.get("es_fragil") else 0,
        "empresa": _texto(paquete.get("empresa")),
        "destinatario": _texto(paquete.get("destinatario")),
        "direccion": _texto(paquete.get("direccion")),
    }


def _texto(valor):
    valor = (valor or "").strip()
    return valor or None


def _entero(valor, nombre):
    """Acepta separadores de miles («12.000» o «12,000»). El signo se conserva
    para que un costo negativo lo rechace el CHECK ``envio_costo_check``."""
    try:
        return int(str(valor).strip().replace(".", "").replace(",", ""))
    except (TypeError, ValueError):
        raise DatoInvalido(f"El {nombre} debe ser un número entero.") from None


def _decimal(valor, nombre):
    try:
        numero = Decimal(str(valor).strip().replace(",", "."))
    except (InvalidOperation, AttributeError):
        numero = None
    if numero is None or not numero.is_finite():
        raise DatoInvalido(f"El {nombre} debe ser un número.")
    return numero
