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

# Dirección legible: "Calle 3 # 7-01 · Edificio 1 · Unidad 101 (Kennedy)".
SQL_DIRECCIONES = """
    SELECT d.id,
           CONCAT(
             tv.nombre, ' ', dg.numero_via,
             IF(dg.es_bis, ' Bis', ''),
             ' # ', dg.numero_cruce, '-', COALESCE(dg.numero_placa, ''),
             ' · ', d.agrupacion_edificio, ' · ', d.unidad_privada
           ) AS etiqueta,
           d.localidad
    FROM direccion d
    JOIN direccion_general dg ON dg.abreviatura = d.direccion
    JOIN tipo_via tv ON tv.abreviatura = dg.id_tipo_via
    ORDER BY d.localidad ASC, d.direccion ASC, d.id ASC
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
