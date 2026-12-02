"""Personas (destinatarios): INSERT, UPDATE y DELETE desde la página (requisito 8).

Permisos usados (``rol_administrador_operativo``, Scripts/vistas_esquema_5.sql):
INSERT y UPDATE sobre persona, correo y telefono, y DELETE sobre persona.

Registrar un destinatario guarda en una sola transacción la persona, su
correo y su teléfono principales: si el teléfono ya existe, no queda la
persona a medias.

Restricciones que se ven desde la página:

* UNIQUE: ``telefono.telefono`` (un teléfono ya registrado).
* PRIMARY KEY: documento o correo repetidos.
* Foránea al borrar: la persona es destinataria de paquetes
  (``fk_paquete_destinatario``) o es conductor (``fk_conductor_persona``).
* NOT NULL: primer nombre y primer apellido.
"""

SQL_LISTAR = """
    SELECT per.num_documento,
           per.tipo_documento,
           per.primer_nombre,
           per.segundo_nombre,
           per.primer_apellido,
           per.segundo_apellido,
           (SELECT t.telefono FROM telefono t
            WHERE t.id_persona = per.num_documento AND t.es_principal = TRUE
            ORDER BY t.telefono LIMIT 1) AS telefono,
           (SELECT c.correo FROM correo c
            WHERE c.id_persona = per.num_documento AND c.es_principal = TRUE
            ORDER BY c.correo LIMIT 1) AS correo,
           COUNT(p.id) AS paquetes_recibidos
    FROM persona per
    LEFT JOIN paquete p ON p.destinatario = per.num_documento
    GROUP BY per.num_documento, per.tipo_documento, per.primer_nombre,
             per.segundo_nombre, per.primer_apellido, per.segundo_apellido
    ORDER BY per.primer_apellido ASC, per.primer_nombre ASC, per.num_documento ASC
"""

SQL_OBTENER = """
    SELECT num_documento, tipo_documento, primer_nombre, segundo_nombre,
           primer_apellido, segundo_apellido
    FROM persona
    WHERE num_documento = %s
"""

SQL_INSERTAR = """
    INSERT INTO persona (num_documento, primer_nombre, segundo_nombre,
                         primer_apellido, segundo_apellido, tipo_documento)
    VALUES (%s, %s, %s, %s, %s, %s)
"""

SQL_INSERTAR_CORREO = """
    INSERT INTO correo (correo, id_persona, nit_empresa, es_principal)
    VALUES (%s, %s, NULL, TRUE)
"""

SQL_INSERTAR_TELEFONO = """
    INSERT INTO telefono (telefono, id_persona, nit_empresa, es_principal)
    VALUES (%s, %s, NULL, TRUE)
"""

SQL_ACTUALIZAR = """
    UPDATE persona
    SET primer_nombre = %s,
        segundo_nombre = %s,
        primer_apellido = %s,
        segundo_apellido = %s,
        tipo_documento = %s
    WHERE num_documento = %s
"""

# correo y telefono de la persona se borran por ON DELETE CASCADE.
SQL_ELIMINAR = """
    DELETE FROM persona
    WHERE num_documento = %s
"""


def listar(bd):
    return bd.consultar(SQL_LISTAR)


def obtener(bd, num_documento):
    return bd.consultar_uno(SQL_OBTENER, (num_documento,))


def insertar(bd, datos):
    """Registra persona + correo + teléfono en una transacción.

    Devuelve un dict con las filas afectadas por tabla. El correo y el
    teléfono son opcionales; si vienen vacíos no se insertan.
    """
    documento = _limpiar(datos.get("num_documento"))
    correo = _limpiar(datos.get("correo"))
    telefono = _limpiar(datos.get("telefono"))
    filas = {"persona": 0, "correo": 0, "telefono": 0}

    with bd.transaccion() as tx:
        filas["persona"] = tx.ejecutar(
            SQL_INSERTAR,
            (
                documento,
                _limpiar(datos.get("primer_nombre")),
                _limpiar(datos.get("segundo_nombre")),
                _limpiar(datos.get("primer_apellido")),
                _limpiar(datos.get("segundo_apellido")),
                _limpiar(datos.get("tipo_documento")),
            ),
        )
        if correo:
            filas["correo"] = tx.ejecutar(SQL_INSERTAR_CORREO, (correo, documento))
        if telefono:
            filas["telefono"] = tx.ejecutar(SQL_INSERTAR_TELEFONO, (telefono, documento))
    return filas


def actualizar(bd, num_documento, datos):
    return bd.ejecutar(
        SQL_ACTUALIZAR,
        (
            _limpiar(datos.get("primer_nombre")),
            _limpiar(datos.get("segundo_nombre")),
            _limpiar(datos.get("primer_apellido")),
            _limpiar(datos.get("segundo_apellido")),
            _limpiar(datos.get("tipo_documento")),
            num_documento,
        ),
    )


def eliminar(bd, num_documento):
    return bd.ejecutar(SQL_ELIMINAR, (num_documento,))


def _limpiar(valor):
    """Quita espacios; un texto vacío se envía como NULL para que lo juzgue NOT NULL."""
    valor = (valor or "").strip()
    return valor or None
