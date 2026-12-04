"""Vehículos: registrar, editar y cambiar de estado.

Permisos (Scripts/vistas_esquema_5.sql): ``rol_admin`` y
``rol_administrador_operativo`` tienen INSERT y UPDATE sobre vehiculo. No hay
DELETE: un vehículo que sale de la flota se pasa a estado Inactivo.

Reglas de la aplicación (el esquema no las puede exigir con un CHECK porque
dependen de otras tablas):

* La placa tiene el formato colombiano: tres letras y tres caracteres
  (ABC123 para carros, ABC12D para motos).
* No se cambia el tipo de vehículo a uno con menos capacidad que el peso que
  ya lleva en un envío activo.
* No se pasa a Mantenimiento ni a Inactivo un vehículo con envíos activos.

Tipo, marca y estado son catálogos: solo se leen para llenar las listas.
"""

from datetime import date

from ..errores import ReglaNegocioError
from .utilidades import con_formato, entero, mayusculas, obligatorio, texto

ESTADOS_ACTIVOS_ENVIO = ("Pendiente", "Recogido", "En tránsito")
ESTADOS_FUERA_DE_SERVICIO = ("Mantenimiento", "Inactivo")

SQL_LISTAR = """
    SELECT v.placa,
           v.modelo,
           v.tipo_vehiculo,
           tv.capacidad_vehiculo,
           v.marca_vehiculo,
           v.estado,
           v.id_conductor,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS conductor,
           (SELECT COUNT(*)
            FROM envio e
            WHERE e.vehiculo = v.placa
              AND e.estado IN ('Pendiente', 'Recogido', 'En tránsito')) AS envios_activos
    FROM vehiculo v
    JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
    LEFT JOIN persona per ON per.num_documento = v.id_conductor
    ORDER BY v.placa ASC
"""

SQL_OBTENER = """
    SELECT placa, modelo, tipo_vehiculo, marca_vehiculo, id_conductor, estado
    FROM vehiculo
    WHERE placa = %s
"""

SQL_INSERTAR = """
    INSERT INTO vehiculo (placa, modelo, tipo_vehiculo, marca_vehiculo, id_conductor, estado)
    VALUES (%s, %s, %s, %s, %s, %s)
"""

SQL_ACTUALIZAR = """
    UPDATE vehiculo
    SET modelo = %s,
        tipo_vehiculo = %s,
        marca_vehiculo = %s,
        id_conductor = %s,
        estado = %s
    WHERE placa = %s
"""

SQL_CAMBIAR_ESTADO = """
    UPDATE vehiculo
    SET estado = %s
    WHERE placa = %s
"""

SQL_CAPACIDAD_TIPO = """
    SELECT capacidad_vehiculo
    FROM tipo_vehiculo
    WHERE tipo = %s
"""

# Peso del envío activo más cargado de este vehículo.
SQL_MAYOR_CARGA_ACTIVA = """
    SELECT COALESCE(MAX(carga.peso), 0) AS peso
    FROM (
      SELECT SUM(p.peso) AS peso
      FROM envio e
      JOIN paquete p ON p.envio = e.id
      WHERE e.vehiculo = %s
        AND e.estado IN ('Pendiente', 'Recogido', 'En tránsito')
      GROUP BY e.id
    ) AS carga
"""

SQL_ENVIOS_ACTIVOS = """
    SELECT COUNT(*) AS total
    FROM envio
    WHERE vehiculo = %s
      AND estado IN ('Pendiente', 'Recogido', 'En tránsito')
"""


def listar(bd):
    return bd.consultar(SQL_LISTAR)


def obtener(bd, placa):
    return bd.consultar_uno(SQL_OBTENER, (placa,))


def insertar(bd, datos):
    placa = con_formato(
        mayusculas(datos.get("placa")),
        r"[A-Z]{3}[0-9]{2}[0-9A-Z]",
        "La placa debe tener tres letras y tres caracteres, por ejemplo ABC123 o ABC12D.",
    )
    return bd.ejecutar(SQL_INSERTAR, (placa, *_campos(datos)))


def actualizar(bd, placa, datos):
    modelo, tipo, marca, conductor, estado = _campos(datos)
    with bd.transaccion() as tx:
        actual = _actual(tx, placa)
        if tipo != actual["tipo_vehiculo"]:
            _validar_capacidad(tx, placa, tipo)
        if estado != actual["estado"]:
            _validar_estado(tx, placa, estado)
        return tx.ejecutar(SQL_ACTUALIZAR, (modelo, tipo, marca, conductor, estado, placa))


def cambiar_estado(bd, placa, estado):
    estado = obligatorio(estado, "estado")
    with bd.transaccion() as tx:
        if estado != _actual(tx, placa)["estado"]:
            _validar_estado(tx, placa, estado)
        return tx.ejecutar(SQL_CAMBIAR_ESTADO, (estado, placa))


def _actual(tx, placa):
    fila = tx.consultar_uno(SQL_OBTENER, (placa,))
    if fila is None:
        raise ReglaNegocioError("El vehículo no existe.")
    return fila


def _campos(datos):
    """modelo, tipo, marca, conductor (opcional) y estado, en orden de columnas."""
    return (
        entero(datos.get("modelo"), "modelo", minimo=1950, maximo=date.today().year + 1,
               opcional=True),
        obligatorio(datos.get("tipo_vehiculo"), "tipo de vehículo"),
        obligatorio(datos.get("marca_vehiculo"), "marca"),
        texto(datos.get("id_conductor")),
        obligatorio(datos.get("estado"), "estado"),
    )


def _validar_capacidad(tx, placa, tipo):
    capacidad = tx.consultar_uno(SQL_CAPACIDAD_TIPO, (tipo,))
    if capacidad is None:
        raise ReglaNegocioError("El tipo de vehículo escogido no existe.")
    carga = tx.consultar_uno(SQL_MAYOR_CARGA_ACTIVA, (placa,))["peso"]
    if carga > capacidad["capacidad_vehiculo"]:
        raise ReglaNegocioError(
            f"Un {tipo.lower()} carga hasta {capacidad['capacidad_vehiculo']} kg y este "
            f"vehículo tiene un envío activo de {carga} kg."
        )


def _validar_estado(tx, placa, estado):
    if estado in ESTADOS_FUERA_DE_SERVICIO and tx.consultar_uno(SQL_ENVIOS_ACTIVOS, (placa,))["total"]:
        raise ReglaNegocioError(
            f"No se puede pasar a «{estado}» un vehículo con envíos pendientes o en curso."
        )
