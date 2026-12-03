"""Listas para llenar los <select> de los formularios.

Las tablas de catálogo (tipo de documento, estados, localidad, etc.) no tienen
pantalla propia: solo se leen aquí, cuando un formulario necesita ofrecer sus
valores para crear un registro nuevo.
"""

SQL_TIPOS_DOCUMENTO = """
    SELECT abreviatura, tipo_documento
    FROM tipo_documento
    ORDER BY tipo_documento ASC, abreviatura ASC
"""

SQL_RUTAS = """
    SELECT id_ruta, localidad
    FROM ruta
    ORDER BY id_ruta ASC
"""

# Se muestran todos los vehículos (también los no aptos) para que la regla
# del negocio la haga cumplir el modelo de envíos y se pueda demostrar.
SQL_VEHICULOS = """
    SELECT v.placa,
           v.tipo_vehiculo,
           tv.capacidad_vehiculo,
           v.estado AS estado_vehiculo,
           c.estado AS estado_conductor
    FROM vehiculo v
    JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
    LEFT JOIN conductor c ON c.num_licencia = v.id_conductor
    ORDER BY v.placa ASC
"""

SQL_EMPRESAS = """
    SELECT nit, razon_social
    FROM empresa
    ORDER BY razon_social ASC, nit ASC
"""

SQL_PERSONAS = """
    SELECT num_documento,
           CONCAT_WS(' ', primer_nombre, primer_apellido) AS nombre
    FROM persona
    ORDER BY primer_apellido ASC, primer_nombre ASC, num_documento ASC
"""

# Dirección legible: "Calle 3A Bis Norte # 7-01 Sur · Edificio 1 · Unidad 101".
# CONCAT_WS omite las partes NULL (letra, cuadrantes).
SQL_DIRECCIONES = """
    SELECT d.id,
           CONCAT(
             CONCAT_WS(' ',
               tv.nombre,
               CONCAT(dg.numero_via, COALESCE(dg.letra_via, '')),
               IF(dg.es_bis, 'Bis', NULL),
               cv.nombre,
               '#',
               CONCAT(dg.numero_cruce, COALESCE(dg.letra_cruce, ''), '-', COALESCE(dg.numero_placa, '')),
               cc.nombre),
             ' · ', d.agrupacion_edificio, ' · ', d.unidad_privada
           ) AS etiqueta,
           d.localidad
    FROM direccion d
    JOIN direccion_general dg  ON dg.abreviatura = d.direccion
    JOIN tipo_via tv           ON tv.abreviatura = dg.id_tipo_via
    LEFT JOIN cuadrante_via cv ON cv.abreviatura = dg.id_cuadrante_via
    LEFT JOIN cuadrante_via cc ON cc.abreviatura = dg.id_cuadrante_cruce
    ORDER BY d.localidad ASC, d.direccion ASC, d.id ASC
"""

# ---- Catálogos de conductores y vehículos (solo para llenar listas) ----
SQL_ESTADOS_CONDUCTOR = """
    SELECT estado FROM estado_conductor ORDER BY estado ASC
"""

SQL_CATEGORIAS_LICENCIA = """
    SELECT categoria FROM categoria_licencia ORDER BY categoria ASC
"""

SQL_TIPOS_VEHICULO = """
    SELECT tipo, capacidad_vehiculo
    FROM tipo_vehiculo
    ORDER BY capacidad_vehiculo ASC, tipo ASC
"""

SQL_MARCAS_VEHICULO = """
    SELECT marca FROM marca_vehiculo ORDER BY marca ASC
"""

SQL_ESTADOS_VEHICULO = """
    SELECT estado FROM estado_vehiculo ORDER BY estado ASC
"""

SQL_CONDUCTORES = """
    SELECT c.num_licencia,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS nombre,
           c.estado
    FROM conductor c
    JOIN persona per ON per.num_documento = c.num_licencia
    ORDER BY per.primer_apellido ASC, per.primer_nombre ASC, c.num_licencia ASC
"""

# Personas que todavía no son conductores (candidatas a registrarse como tal).
SQL_PERSONAS_SIN_CONDUCTOR = """
    SELECT per.num_documento,
           CONCAT_WS(' ', per.primer_nombre, per.primer_apellido) AS nombre
    FROM persona per
    WHERE NOT EXISTS (
      SELECT 1 FROM conductor c WHERE c.num_licencia = per.num_documento
    )
    ORDER BY per.primer_apellido ASC, per.primer_nombre ASC, per.num_documento ASC
"""

# ---- Catálogos de direcciones (solo para llenar listas) ----
SQL_TIPOS_VIA = """
    SELECT abreviatura, nombre FROM tipo_via ORDER BY nombre ASC
"""

SQL_CUADRANTES = """
    SELECT abreviatura, nombre FROM cuadrante_via ORDER BY nombre ASC
"""

SQL_LOCALIDADES = """
    SELECT nombre FROM localidad ORDER BY nombre ASC
"""

# Orden natural: "Edificio 2" antes que "Edificio 10".
SQL_EDIFICIOS = """
    SELECT edificio
    FROM agrupacion_edificio
    ORDER BY CHAR_LENGTH(edificio) ASC, edificio ASC
"""

SQL_TIPOS_DESTINO = """
    SELECT tipo FROM tipo_destino ORDER BY tipo ASC
"""


def tipos_documento(bd):
    return bd.consultar(SQL_TIPOS_DOCUMENTO)


def rutas(bd):
    return bd.consultar(SQL_RUTAS)


def vehiculos(bd):
    return bd.consultar(SQL_VEHICULOS)


def empresas(bd):
    return bd.consultar(SQL_EMPRESAS)


def personas(bd):
    return bd.consultar(SQL_PERSONAS)


def direcciones(bd):
    return bd.consultar(SQL_DIRECCIONES)


def estados_conductor(bd):
    return bd.consultar(SQL_ESTADOS_CONDUCTOR)


def categorias_licencia(bd):
    return bd.consultar(SQL_CATEGORIAS_LICENCIA)


def tipos_vehiculo(bd):
    return bd.consultar(SQL_TIPOS_VEHICULO)


def marcas_vehiculo(bd):
    return bd.consultar(SQL_MARCAS_VEHICULO)


def estados_vehiculo(bd):
    return bd.consultar(SQL_ESTADOS_VEHICULO)


def conductores(bd):
    return bd.consultar(SQL_CONDUCTORES)


def personas_sin_conductor(bd):
    return bd.consultar(SQL_PERSONAS_SIN_CONDUCTOR)


def tipos_via(bd):
    return bd.consultar(SQL_TIPOS_VIA)


def cuadrantes(bd):
    return bd.consultar(SQL_CUADRANTES)


def localidades(bd):
    return bd.consultar(SQL_LOCALIDADES)


def edificios(bd):
    return bd.consultar(SQL_EDIFICIOS)


def tipos_destino(bd):
    return bd.consultar(SQL_TIPOS_DESTINO)
