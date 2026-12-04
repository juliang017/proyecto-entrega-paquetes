"""Envíos: registrar un envío y asignarle paquetes que ya existen (requisito 9).

Registrar un envío es una transacción sobre dos tablas:

1. Regla del negocio de la aplicación (``validar_regla_vehiculo``).
2. INSERT del envío.
3. UPDATE de cada paquete escogido para asignarlo al envío (opcional). El
   trigger ``trg_validar_paquete_envio_update`` rechaza la asignación si la
   localidad del paquete no es la de la ruta o si se supera la capacidad del
   vehículo.
4. COMMIT. Si cualquier paso falla, ROLLBACK: no queda ni el envío ni las
   asignaciones.

Asignar paquetes a un envío existente repite el paso 3 en su propia transacción.

Permisos (Scripts/vistas_esquema_5.sql), rol_administrador_operativo:
INSERT en envio y UPDATE (envio) en paquete.
"""

import uuid
from dataclasses import dataclass, field

from ..errores import DatoInvalido, ErrorAplicacion, ReglaNegocioError

# Regla del negocio implementada en la aplicación: un envío solo se programa en
# un vehículo en uno de estos estados y con conductor Activo.
ESTADOS_VEHICULO_PERMITIDOS = ("Disponible", "En ruta", "Reservado")
ESTADO_CONDUCTOR_REQUERIDO = "Activo"
ESTADO_INICIAL_ENVIO = "Pendiente"

SQL_CONTEOS = """
    SELECT (SELECT COUNT(*) FROM envio)                       AS envios,
           (SELECT COUNT(*) FROM paquete WHERE envio IS NULL) AS paquetes_sin_envio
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

# Solo asigna si el paquete todavía no tiene envío (si no, 0 filas afectadas).
SQL_ASIGNAR_PAQUETE = """
    UPDATE paquete
    SET envio = %s
    WHERE id = %s
      AND envio IS NULL
"""

SQL_ENVIO_PENDIENTE = """
    SELECT id
    FROM envio
    WHERE id = %s
      AND estado = 'Pendiente'
"""

# Paquetes que se pueden asignar: los que no tienen envío.
SQL_PAQUETES_SIN_ENVIO = """
    SELECT p.id,
           p.descripcion,
           p.peso,
           emp.razon_social AS empresa,
           d.localidad
    FROM paquete p
    JOIN empresa emp  ON emp.nit = p.empresa
    JOIN direccion d  ON d.id = p.direccion
    WHERE p.envio IS NULL
    ORDER BY d.localidad ASC, p.descripcion ASC, p.id ASC
"""

# Envíos pendientes, con la carga que ya llevan (LEFT JOIN: los vacíos salen en 0).
SQL_ENVIOS_PENDIENTES = """
    SELECT e.id,
           e.fecha_solicitud,
           e.id_ruta,
           r.localidad,
           e.vehiculo,
           tv.capacidad_vehiculo,
           COUNT(p.id)              AS paquetes,
           COALESCE(SUM(p.peso), 0) AS peso_actual
    FROM envio e
    JOIN ruta r           ON r.id_ruta = e.id_ruta
    JOIN vehiculo v       ON v.placa = e.vehiculo
    JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
    LEFT JOIN paquete p   ON p.envio = e.id
    WHERE e.estado = 'Pendiente'
    GROUP BY e.id, e.fecha_solicitud, e.id_ruta, r.localidad, e.vehiculo, tv.capacidad_vehiculo
    ORDER BY e.fecha_solicitud DESC, e.id ASC
"""

# Registrar la entrega (UPDATE). rol_conductor no tiene este permiso.
SQL_REGISTRAR_ENTREGA = """
    UPDATE envio
    SET estado = 'Entregado',
        fecha_entrega = NOW()
    WHERE id = %s
      AND estado IN ('Recogido', 'En tránsito')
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

def conteos(bd):
    return bd.consultar_uno(SQL_CONTEOS)

def paquetes_sin_envio(bd):
    return bd.consultar(SQL_PAQUETES_SIN_ENVIO)

def envios_pendientes(bd):
    return bd.consultar(SQL_ENVIOS_PENDIENTES)

def registrar_entrega(bd, id_envio):
    return bd.ejecutar(SQL_REGISTRAR_ENTREGA, (id_envio,))

def validar_regla_vehiculo(tx, placa):
    """Regla del negocio: vehículo en estado permitido y conductor Activo."""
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

def registrar_envio(bd, envio, ids_paquetes):
    """INSERT del envío + UPDATE de los paquetes escogidos, en una transacción."""
    resultado = ResultadoTransaccion()
    resultado.conteo_antes = conteos(bd)
    try:
        costo = _entero(envio.get("costo"), "costo")
        id_envio = str(uuid.uuid4())
        with bd.transaccion() as tx:
            resultado.paso("START TRANSACTION")
            fila = validar_regla_vehiculo(tx, envio.get("vehiculo"))
            resultado.paso(
                f"Validación: vehículo {fila['placa']} «{fila['estado_vehiculo']}», "
                f"conductor «{fila['estado_conductor']}»"
            )
            filas = tx.ejecutar(
                SQL_INSERTAR_ENVIO,
                (id_envio, costo, _texto(envio.get("observacion")), ESTADO_INICIAL_ENVIO,
                 envio.get("vehiculo"), envio.get("id_ruta")),
            )
            resultado.paso(f"INSERT INTO envio → {filas} fila(s) afectada(s)")
            _asignar(tx, id_envio, ids_paquetes, resultado)

        _terminar_bien(resultado, id_envio,
                       f"Envío registrado con {len(ids_paquetes)} paquete(s) asignado(s).")
    except ErrorAplicacion as error:
        _terminar_mal(resultado, error)
    resultado.conteo_despues = conteos(bd)
    return resultado

def asignar_paquetes(bd, id_envio, ids_paquetes):
    """UPDATE de varios paquetes hacia un envío pendiente, en una transacción."""
    resultado = ResultadoTransaccion()
    resultado.conteo_antes = conteos(bd)
    try:
        if not ids_paquetes:
            raise DatoInvalido("Escoja al menos un paquete para asignar.")
        with bd.transaccion() as tx:
            resultado.paso("START TRANSACTION")
            if tx.consultar_uno(SQL_ENVIO_PENDIENTE, (id_envio,)) is None:
                raise ReglaNegocioError("Solo se pueden asignar paquetes a envíos pendientes.")
            _asignar(tx, id_envio, ids_paquetes, resultado)

        _terminar_bien(resultado, id_envio,
                       f"Se asignaron {len(ids_paquetes)} paquete(s) al envío.")
    except ErrorAplicacion as error:
        _terminar_mal(resultado, error)
    resultado.conteo_despues = conteos(bd)
    return resultado

def _asignar(tx, id_envio, ids_paquetes, resultado):
    """Un UPDATE por paquete. Si alguno falla, la excepción provoca el ROLLBACK."""
    for numero, id_paquete in enumerate(ids_paquetes, start=1):
        filas = tx.ejecutar(SQL_ASIGNAR_PAQUETE, (id_envio, id_paquete))
        if filas == 0:
            raise ReglaNegocioError(
                "Uno de los paquetes ya fue asignado a otro envío. No se guardó ningún cambio."
            )
        resultado.paso(f"UPDATE paquete SET envio (paquete {numero}) → {filas} fila(s) afectada(s)")

def _terminar_bien(resultado, id_envio, mensaje):
    resultado.paso("COMMIT")
    resultado.exito = True
    resultado.id_envio = id_envio
    resultado.estado_final = "COMMIT"
    resultado.mensaje = mensaje

def _terminar_mal(resultado, error):
    # transaccion() ya hizo ROLLBACK si el error ocurrió dentro del bloque.
    en_transaccion = any(p["descripcion"] == "START TRANSACTION" for p in resultado.pasos)
    resultado.paso(f"Error: {error.mensaje}", ok=False)
    if en_transaccion:
        resultado.paso("ROLLBACK: se deshizo todo lo hecho en esta transacción")
        resultado.estado_final = "ROLLBACK"
    else:
        resultado.estado_final = "Sin transacción (los datos no pasaron la validación)"
    resultado.mensaje = error.mensaje

def _texto(valor):
    valor = (valor or "").strip()
    return valor or None

def _entero(valor, nombre):
    """Acepta «12.000» o «12,000». Un negativo lo rechaza el CHECK envio_costo_check."""
    try:
        return int(str(valor).strip().replace(".", "").replace(",", ""))
    except (TypeError, ValueError):
        raise DatoInvalido(f"El {nombre} debe ser un número entero.") from None


# ====================================================================== #
# Seguimiento: listar, cambiar de estado, editar y quitar paquetes
# ====================================================================== #
# Cambios de estado permitidos. Entregado y Cancelado son finales.
TRANSICIONES = {
    "Pendiente": ("Recogido", "Cancelado"),
    "Recogido": ("En tránsito", "Entregado", "Cancelado"),
    "En tránsito": ("Entregado", "Cancelado"),
}

ACCIONES_ESTADO = {
    "Recogido": "Marcar recogido",
    "En tránsito": "Marcar en tránsito",
    "Entregado": "Registrar entrega",
    "Cancelado": "Cancelar envío",
}

SQL_LISTAR_ENVIOS = """
    SELECT e.id,
           e.fecha_solicitud,
           e.estado,
           e.id_ruta,
           r.localidad,
           e.vehiculo,
           e.costo,
           (SELECT COUNT(*) FROM paquete p WHERE p.envio = e.id) AS paquetes
    FROM envio e
    JOIN ruta r ON r.id_ruta = e.id_ruta
    ORDER BY e.fecha_solicitud DESC, e.id ASC
"""

SQL_LISTAR_ENVIOS_POR_ESTADO = """
    SELECT e.id,
           e.fecha_solicitud,
           e.estado,
           e.id_ruta,
           r.localidad,
           e.vehiculo,
           e.costo,
           (SELECT COUNT(*) FROM paquete p WHERE p.envio = e.id) AS paquetes
    FROM envio e
    JOIN ruta r ON r.id_ruta = e.id_ruta
    WHERE e.estado = %s
    ORDER BY e.fecha_solicitud DESC, e.id ASC
"""

SQL_ESTADOS_ENVIO = """
    SELECT estado FROM estado_envio ORDER BY estado ASC
"""

SQL_ENVIO_CON_CARGA = """
    SELECT e.id,
           e.estado,
           e.id_ruta,
           e.vehiculo,
           e.costo,
           e.observacion,
           (SELECT COUNT(*) FROM paquete p WHERE p.envio = e.id)                AS paquetes,
           (SELECT COALESCE(SUM(p.peso), 0) FROM paquete p WHERE p.envio = e.id) AS peso
    FROM envio e
    WHERE e.id = %s
"""

# Cada UPDATE exige el estado actual en el WHERE: si otro usuario ya lo
# cambió, afecta 0 filas en vez de saltarse un paso.
SQL_MARCAR_RECOGIDO = """
    UPDATE envio
    SET estado = 'Recogido',
        fecha_recorrido = NOW()
    WHERE id = %s
      AND estado = 'Pendiente'
"""

SQL_MARCAR_EN_TRANSITO = """
    UPDATE envio
    SET estado = 'En tránsito',
        fecha_recorrido = COALESCE(fecha_recorrido, NOW())
    WHERE id = %s
      AND estado = 'Recogido'
"""

SQL_CANCELAR = """
    UPDATE envio
    SET estado = 'Cancelado'
    WHERE id = %s
      AND estado IN ('Pendiente', 'Recogido', 'En tránsito')
"""

# Al cancelar, los paquetes quedan libres para asignarlos a otro envío.
SQL_LIBERAR_PAQUETES = """
    UPDATE paquete
    SET envio = NULL
    WHERE envio = %s
"""

SQL_POR_ESTADO = {
    "Recogido": SQL_MARCAR_RECOGIDO,
    "En tránsito": SQL_MARCAR_EN_TRANSITO,
    "Entregado": SQL_REGISTRAR_ENTREGA,
    "Cancelado": SQL_CANCELAR,
}

SQL_CAPACIDAD_VEHICULO = """
    SELECT tv.capacidad_vehiculo
    FROM vehiculo v
    JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
    WHERE v.placa = %s
"""

SQL_ACTUALIZAR_ENVIO = """
    UPDATE envio
    SET costo = %s,
        observacion = %s,
        vehiculo = %s,
        id_ruta = %s
    WHERE id = %s
      AND estado = 'Pendiente'
"""

SQL_QUITAR_PAQUETE = """
    UPDATE paquete
    SET envio = NULL
    WHERE id = %s
      AND envio = %s
"""


def listar(bd, estado=""):
    estado = _texto(estado)
    if estado:
        return bd.consultar(SQL_LISTAR_ENVIOS_POR_ESTADO, (estado,))
    return bd.consultar(SQL_LISTAR_ENVIOS)


def estados(bd):
    return bd.consultar(SQL_ESTADOS_ENVIO)


def obtener_para_editar(bd, id_envio):
    return bd.consultar_uno(SQL_ENVIO_CON_CARGA, (id_envio,))


def siguientes_estados(estado):
    """Estados a los que puede pasar un envío, con el texto del botón."""
    return [(e, ACCIONES_ESTADO[e]) for e in TRANSICIONES.get(estado, ())]


def cambiar_estado(bd, id_envio, nuevo):
    """Cambia el estado según TRANSICIONES. Devuelve un dict con filas por tabla.

    Reglas de la aplicación:
    * Un envío sin paquetes no se puede recoger.
    * Al cancelar, sus paquetes se liberan (UPDATE en envio y paquete, en una
      transacción).
    """
    if nuevo not in SQL_POR_ESTADO:
        raise DatoInvalido("El estado escogido no es válido.")
    filas = {"envio": 0, "paquete": 0}
    with bd.transaccion() as tx:
        actual = tx.consultar_uno(SQL_ENVIO_CON_CARGA, (id_envio,))
        if actual is None:
            raise ReglaNegocioError("El envío no existe.")
        if nuevo not in TRANSICIONES.get(actual["estado"], ()):
            raise ReglaNegocioError(
                f"Un envío en estado «{actual['estado']}» no puede pasar a «{nuevo}»."
            )
        if nuevo == "Recogido" and actual["paquetes"] == 0:
            raise ReglaNegocioError("No se puede recoger un envío que no tiene paquetes.")
        filas["envio"] = tx.ejecutar(SQL_POR_ESTADO[nuevo], (id_envio,))
        if nuevo == "Cancelado":
            filas["paquete"] = tx.ejecutar(SQL_LIBERAR_PAQUETES, (id_envio,))
    return filas


def editar(bd, id_envio, datos):
    """Edita un envío Pendiente.

    Reglas de la aplicación:
    * Solo se editan envíos Pendiente.
    * Si ya tiene paquetes, no se cambia la ruta (los paquetes son de esa localidad).
    * El vehículo debe cumplir la regla del negocio y tener capacidad para la carga.
    """
    costo = _entero(datos.get("costo"), "costo")
    vehiculo = _texto(datos.get("vehiculo"))
    ruta = _texto(datos.get("id_ruta"))
    with bd.transaccion() as tx:
        actual = tx.consultar_uno(SQL_ENVIO_CON_CARGA, (id_envio,))
        if actual is None:
            raise ReglaNegocioError("El envío no existe.")
        if actual["estado"] != "Pendiente":
            raise ReglaNegocioError("Solo se pueden editar envíos pendientes.")
        if ruta != actual["id_ruta"] and actual["paquetes"]:
            raise ReglaNegocioError(
                "No se puede cambiar la ruta de un envío que ya tiene paquetes. "
                "Quite primero los paquetes."
            )
        if vehiculo != actual["vehiculo"]:
            validar_regla_vehiculo(tx, vehiculo)
            capacidad = tx.consultar_uno(SQL_CAPACIDAD_VEHICULO, (vehiculo,))
            if capacidad and actual["peso"] > capacidad["capacidad_vehiculo"]:
                raise ReglaNegocioError(
                    f"El vehículo {vehiculo} carga hasta {capacidad['capacidad_vehiculo']} kg "
                    f"y el envío lleva {actual['peso']} kg."
                )
        return tx.ejecutar(
            SQL_ACTUALIZAR_ENVIO,
            (costo, _texto(datos.get("observacion")), vehiculo, ruta, id_envio),
        )


def quitar_paquete(bd, id_envio, id_paquete):
    """Saca un paquete de un envío Pendiente; el paquete queda sin envío."""
    with bd.transaccion() as tx:
        if tx.consultar_uno(SQL_ENVIO_PENDIENTE, (id_envio,)) is None:
            raise ReglaNegocioError("Solo se pueden quitar paquetes de envíos pendientes.")
        return tx.ejecutar(SQL_QUITAR_PAQUETE, (id_paquete, id_envio))
