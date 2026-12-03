"""Direcciones: dirección general (la vía) y sus unidades (direccion).

Cómo está modelada la dirección en el esquema (esquema_5.sql):

* ``direccion_general``: la dirección de la vía, por ejemplo
  «Calle 3A Bis Norte # 7-01 Sur», con su localidad. La llave es
  ``abreviatura`` (VARCHAR 50).
* ``direccion``: una unidad dentro de esa dirección general (edificio, tipo de
  destino y unidad privada, por ejemplo «Edificio 4 · Apartamento · Unidad
  302»). Su llave es un UUID y apunta a ``direccion_general`` con la columna
  ``direccion``. Los paquetes apuntan a esta tabla.
* Las dos tablas tienen columna ``localidad``. El trigger de paquetes compara
  la localidad de ``direccion`` (no la de ``direccion_general``) con la de la
  ruta del envío.

Reglas que el esquema no hace cumplir y por eso las aplica este módulo:

1. La localidad de una unidad es siempre la de su dirección general. El
   usuario no la escoge: se copia al crear o mover la unidad, y si cambia la
   localidad de la dirección general se actualiza en todas sus unidades
   (UPDATE en las dos tablas, en una transacción).
2. No se cambia la localidad de una dirección si alguno de sus paquetes ya
   está asignado a un envío: el paquete quedaría en una ruta de otra
   localidad, algo que el trigger rechaza al asignar pero no vigila después.
3. La abreviatura se arma con los componentes al crear la dirección
   (por ejemplo «CL 3A BIS N # 7-01 S»). No se cambia al editar porque es la
   llave y ``direccion`` la referencia sin ON UPDATE CASCADE.

Permisos (Scripts/vistas_esquema_5.sql): ``rol_empresa`` tiene INSERT y
UPDATE sobre direccion_general y direccion; ``rol_administrador_operativo``
tiene SELECT sobre ambas. No hay DELETE.

Las listas de tipo de vía, cuadrante, localidad, edificio y tipo de destino
son catálogos: solo se leen para llenar los formularios.
"""

from ..errores import ReglaNegocioError
from .utilidades import booleano, con_formato, mayusculas, obligatorio, texto

# ---------------------------------------------------------------------- #
# Dirección general
# ---------------------------------------------------------------------- #
SQL_LISTAR_GENERALES = """
    SELECT dg.abreviatura,
           CONCAT_WS(' ',
             tv.nombre,
             CONCAT(dg.numero_via, COALESCE(dg.letra_via, '')),
             IF(dg.es_bis, 'Bis', NULL),
             cv.nombre,
             '#',
             CONCAT(dg.numero_cruce, COALESCE(dg.letra_cruce, ''), '-', COALESCE(dg.numero_placa, '')),
             cc.nombre) AS texto,
           dg.localidad,
           (SELECT COUNT(*) FROM direccion d WHERE d.direccion = dg.abreviatura) AS unidades
    FROM direccion_general dg
    JOIN tipo_via tv           ON tv.abreviatura = dg.id_tipo_via
    LEFT JOIN cuadrante_via cv ON cv.abreviatura = dg.id_cuadrante_via
    LEFT JOIN cuadrante_via cc ON cc.abreviatura = dg.id_cuadrante_cruce
    ORDER BY dg.localidad ASC, dg.abreviatura ASC
"""

SQL_LISTAR_GENERALES_POR_LOCALIDAD = """
    SELECT dg.abreviatura,
           CONCAT_WS(' ',
             tv.nombre,
             CONCAT(dg.numero_via, COALESCE(dg.letra_via, '')),
             IF(dg.es_bis, 'Bis', NULL),
             cv.nombre,
             '#',
             CONCAT(dg.numero_cruce, COALESCE(dg.letra_cruce, ''), '-', COALESCE(dg.numero_placa, '')),
             cc.nombre) AS texto,
           dg.localidad,
           (SELECT COUNT(*) FROM direccion d WHERE d.direccion = dg.abreviatura) AS unidades
    FROM direccion_general dg
    JOIN tipo_via tv           ON tv.abreviatura = dg.id_tipo_via
    LEFT JOIN cuadrante_via cv ON cv.abreviatura = dg.id_cuadrante_via
    LEFT JOIN cuadrante_via cc ON cc.abreviatura = dg.id_cuadrante_cruce
    WHERE dg.localidad = %s
    ORDER BY dg.abreviatura ASC
"""

SQL_OBTENER_GENERAL = """
    SELECT dg.abreviatura,
           dg.id_tipo_via,
           dg.numero_via,
           dg.letra_via,
           dg.es_bis,
           dg.id_cuadrante_via,
           dg.numero_cruce,
           dg.letra_cruce,
           dg.numero_placa,
           dg.id_cuadrante_cruce,
           dg.localidad,
           CONCAT_WS(' ',
             tv.nombre,
             CONCAT(dg.numero_via, COALESCE(dg.letra_via, '')),
             IF(dg.es_bis, 'Bis', NULL),
             cv.nombre,
             '#',
             CONCAT(dg.numero_cruce, COALESCE(dg.letra_cruce, ''), '-', COALESCE(dg.numero_placa, '')),
             cc.nombre) AS texto
    FROM direccion_general dg
    JOIN tipo_via tv           ON tv.abreviatura = dg.id_tipo_via
    LEFT JOIN cuadrante_via cv ON cv.abreviatura = dg.id_cuadrante_via
    LEFT JOIN cuadrante_via cc ON cc.abreviatura = dg.id_cuadrante_cruce
    WHERE dg.abreviatura = %s
"""

SQL_INSERTAR_GENERAL = """
    INSERT INTO direccion_general
      (abreviatura, id_tipo_via, numero_via, letra_via, es_bis, id_cuadrante_via,
       numero_cruce, letra_cruce, numero_placa, id_cuadrante_cruce, localidad)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

SQL_ACTUALIZAR_GENERAL = """
    UPDATE direccion_general
    SET id_tipo_via = %s,
        numero_via = %s,
        letra_via = %s,
        es_bis = %s,
        id_cuadrante_via = %s,
        numero_cruce = %s,
        letra_cruce = %s,
        numero_placa = %s,
        id_cuadrante_cruce = %s,
        localidad = %s
    WHERE abreviatura = %s
"""

# Regla 1: las unidades siguen la localidad de su dirección general.
SQL_SINCRONIZAR_LOCALIDAD = """
    UPDATE direccion
    SET localidad = %s
    WHERE direccion = %s
      AND localidad <> %s
"""

# Regla 2: paquetes de esta dirección general que ya están en un envío.
SQL_PAQUETES_EN_ENVIO_DE_GENERAL = """
    SELECT COUNT(*) AS total
    FROM paquete p
    JOIN direccion d ON d.id = p.direccion
    WHERE d.direccion = %s
      AND p.envio IS NOT NULL
"""

# ---------------------------------------------------------------------- #
# Unidades (tabla direccion)
# ---------------------------------------------------------------------- #
SQL_UNIDADES_DE_GENERAL = """
    SELECT d.id,
           d.agrupacion_edificio,
           d.tipo_destino,
           d.unidad_privada,
           d.localidad,
           (SELECT COUNT(*) FROM paquete p WHERE p.direccion = d.id) AS paquetes
    FROM direccion d
    WHERE d.direccion = %s
    ORDER BY CHAR_LENGTH(d.agrupacion_edificio) ASC, d.agrupacion_edificio ASC,
             d.unidad_privada ASC, d.id ASC
"""

SQL_OBTENER_UNIDAD = """
    SELECT d.id,
           d.direccion,
           d.agrupacion_edificio,
           d.tipo_destino,
           d.unidad_privada,
           d.localidad
    FROM direccion d
    WHERE d.id = %s
"""

SQL_LOCALIDAD_DE_GENERAL = """
    SELECT localidad
    FROM direccion_general
    WHERE abreviatura = %s
"""

# El id lo genera MySQL (DEFAULT (UUID())); la localidad la pone la aplicación.
SQL_INSERTAR_UNIDAD = """
    INSERT INTO direccion (direccion, agrupacion_edificio, tipo_destino, unidad_privada, localidad)
    VALUES (%s, %s, %s, %s, %s)
"""

SQL_ACTUALIZAR_UNIDAD = """
    UPDATE direccion
    SET direccion = %s,
        agrupacion_edificio = %s,
        tipo_destino = %s,
        unidad_privada = %s,
        localidad = %s
    WHERE id = %s
"""

SQL_PAQUETES_EN_ENVIO_DE_UNIDAD = """
    SELECT COUNT(*) AS total
    FROM paquete p
    WHERE p.direccion = %s
      AND p.envio IS NOT NULL
"""


# ---------------------------------------------------------------------- #
# Consultas
# ---------------------------------------------------------------------- #
def listar_generales(bd, localidad=""):
    localidad = texto(localidad, 50)
    if localidad:
        return bd.consultar(SQL_LISTAR_GENERALES_POR_LOCALIDAD, (localidad,))
    return bd.consultar(SQL_LISTAR_GENERALES)


def obtener_general(bd, abreviatura):
    return bd.consultar_uno(SQL_OBTENER_GENERAL, (abreviatura,))


def unidades(bd, abreviatura):
    return bd.consultar(SQL_UNIDADES_DE_GENERAL, (abreviatura,))


def obtener_unidad(bd, id_unidad):
    return bd.consultar_uno(SQL_OBTENER_UNIDAD, (id_unidad,))


# ---------------------------------------------------------------------- #
# Dirección general: crear y editar
# ---------------------------------------------------------------------- #
def insertar_general(bd, datos):
    """Crea la dirección general. Devuelve (abreviatura, filas afectadas)."""
    componentes = _componentes(datos)
    abreviatura = armar_abreviatura(componentes)
    filas = bd.ejecutar(SQL_INSERTAR_GENERAL, (abreviatura, *_valores(componentes)))
    return abreviatura, filas


def actualizar_general(bd, abreviatura, datos):
    """Edita la dirección general y mantiene la localidad de sus unidades.

    Devuelve un dict con las filas afectadas en cada tabla.
    """
    componentes = _componentes(datos)
    with bd.transaccion() as tx:
        actual = tx.consultar_uno(SQL_LOCALIDAD_DE_GENERAL, (abreviatura,))
        if actual is None:
            raise ReglaNegocioError("La dirección no existe.")
        cambia_localidad = actual["localidad"] != componentes["localidad"]
        if cambia_localidad and _total(tx, SQL_PAQUETES_EN_ENVIO_DE_GENERAL, abreviatura):
            raise ReglaNegocioError(
                "No se puede cambiar la localidad: esta dirección tiene paquetes "
                "asignados a envíos de su ruta actual."
            )
        filas_general = tx.ejecutar(SQL_ACTUALIZAR_GENERAL, (*_valores(componentes), abreviatura))
        filas_unidades = 0
        if cambia_localidad:
            filas_unidades = tx.ejecutar(
                SQL_SINCRONIZAR_LOCALIDAD,
                (componentes["localidad"], abreviatura, componentes["localidad"]),
            )
    return {"direccion_general": filas_general, "direccion": filas_unidades}


# ---------------------------------------------------------------------- #
# Unidades: crear y editar
# ---------------------------------------------------------------------- #
def insertar_unidad(bd, abreviatura, datos):
    """Agrega una unidad a la dirección general, con la localidad de esta."""
    edificio, destino, unidad = _datos_unidad(datos)
    with bd.transaccion() as tx:
        localidad = _localidad_general(tx, abreviatura)
        return tx.ejecutar(SQL_INSERTAR_UNIDAD, (abreviatura, edificio, destino, unidad, localidad))


def actualizar_unidad(bd, id_unidad, datos):
    """Edita la unidad; puede moverla a otra dirección general.

    Si al moverla cambia de localidad y tiene paquetes en envíos, se rechaza.
    """
    edificio, destino, unidad = _datos_unidad(datos)
    nueva_general = obligatorio(datos.get("direccion"), "dirección general")
    with bd.transaccion() as tx:
        actual = tx.consultar_uno(SQL_OBTENER_UNIDAD, (id_unidad,))
        if actual is None:
            raise ReglaNegocioError("La dirección no existe.")
        localidad = _localidad_general(tx, nueva_general)
        if localidad != actual["localidad"] and _total(tx, SQL_PAQUETES_EN_ENVIO_DE_UNIDAD, id_unidad):
            raise ReglaNegocioError(
                "No se puede mover la dirección a otra localidad: tiene paquetes "
                "asignados a envíos de su ruta actual."
            )
        return tx.ejecutar(
            SQL_ACTUALIZAR_UNIDAD, (nueva_general, edificio, destino, unidad, localidad, id_unidad)
        )


# ---------------------------------------------------------------------- #
# Ayudantes
# ---------------------------------------------------------------------- #
def armar_abreviatura(c):
    """«CL 3A BIS N # 7-01 S» a partir de los componentes (máximo 50 caracteres)."""
    partes = [c["id_tipo_via"], c["numero_via"] + (c["letra_via"] or "")]
    if c["es_bis"]:
        partes.append("BIS")
    if c["id_cuadrante_via"]:
        partes.append(c["id_cuadrante_via"])
    placa = f"-{c['numero_placa']}" if c["numero_placa"] else ""
    partes += ["#", c["numero_cruce"] + (c["letra_cruce"] or "") + placa]
    if c["id_cuadrante_cruce"]:
        partes.append(c["id_cuadrante_cruce"])
    return " ".join(partes)[:50]


def _componentes(datos):
    """Lee y valida los componentes de la dirección general.

    El CHECK de cuadrantes distintos y las llaves foráneas los valida la base.
    """
    numero = r"[0-9]{1,5}"
    return {
        "id_tipo_via": obligatorio(datos.get("id_tipo_via"), "tipo de vía"),
        "numero_via": con_formato(texto(datos.get("numero_via")), numero,
                                  "El número de la vía debe tener entre 1 y 5 dígitos."),
        "letra_via": _letra(datos.get("letra_via"), 1, "La letra de la vía debe ser una sola letra."),
        "es_bis": booleano(datos.get("es_bis")),
        "id_cuadrante_via": texto(datos.get("id_cuadrante_via")),
        "numero_cruce": con_formato(texto(datos.get("numero_cruce")), numero,
                                    "El número del cruce debe tener entre 1 y 5 dígitos."),
        "letra_cruce": _letra(datos.get("letra_cruce"), 5,
                              "La letra del cruce debe tener entre 1 y 5 letras."),
        "numero_placa": _opcional_con_formato(datos.get("numero_placa"), numero,
                                              "El número de placa debe tener entre 1 y 5 dígitos."),
        "id_cuadrante_cruce": texto(datos.get("id_cuadrante_cruce")),
        "localidad": obligatorio(datos.get("localidad"), "localidad"),
    }


def _valores(c):
    """Componentes en el orden de las columnas de los INSERT/UPDATE."""
    return (c["id_tipo_via"], c["numero_via"], c["letra_via"], c["es_bis"],
            c["id_cuadrante_via"], c["numero_cruce"], c["letra_cruce"],
            c["numero_placa"], c["id_cuadrante_cruce"], c["localidad"])


def _datos_unidad(datos):
    return (
        obligatorio(datos.get("agrupacion_edificio"), "edificio"),
        obligatorio(datos.get("tipo_destino"), "tipo de destino"),
        obligatorio(datos.get("unidad_privada"), "unidad"),
    )


def _localidad_general(tx, abreviatura):
    fila = tx.consultar_uno(SQL_LOCALIDAD_DE_GENERAL, (abreviatura,))
    if fila is None:
        raise ReglaNegocioError("La dirección general escogida no existe.")
    return fila["localidad"]


def _total(tx, sql, parametro):
    return tx.consultar_uno(sql, (parametro,))["total"]


def _letra(valor, maximo, mensaje):
    valor = mayusculas(valor)
    if valor is None:
        return None
    return con_formato(valor, rf"[A-Z]{{1,{maximo}}}", mensaje)


def _opcional_con_formato(valor, expresion, mensaje):
    valor = texto(valor)
    return None if valor is None else con_formato(valor, expresion, mensaje)
