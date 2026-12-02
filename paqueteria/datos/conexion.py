"""Capa de datos: conexión a MySQL y ejecución de sentencias (requisito 1).

Este es el único módulo que importa el controlador de MySQL
(``mysql-connector-python``). Los modelos le pasan el SQL escrito a mano y los
parámetros; nunca arman la sentencia pegando texto del usuario.

Decisiones:

* **Sentencias preparadas siempre** (requisito 10). Todos los cursores se
  crean con ``prepared=True``: el SQL viaja al servidor con marcadores ``%s``
  (el controlador los convierte en ``?``) y los datos viajan aparte, en el
  protocolo binario. Así un texto como ``' OR '1'='1`` es solo un dato.
* **Cerrar lo que se abre.** Cada cursor se cierra en un ``finally``. La
  conexión se abre la primera vez que se necesita en una petición y se cierra
  al terminar la petición (``cerrar_bd`` se registra en ``teardown_appcontext``).
* **Base caída o dormida.** ``connection_timeout`` limita la espera; cualquier
  error al conectar se traduce a ``BaseDatosNoDisponible`` y la página muestra
  un aviso en vez de romperse.
* **autocommit=True** para sentencias sueltas; las operaciones de varias
  tablas usan ``transaccion()``, que abre una transacción explícita con
  COMMIT si todo sale bien y ROLLBACK si algo falla (requisito 9).
"""

import logging
from contextlib import contextmanager

import mysql.connector

from ..errores import BaseDatosNoDisponible
from .traductor_errores import traducir

log = logging.getLogger(__name__)


class BaseDatos:
    """Acceso a la base con las credenciales de un perfil (consulta u operación)."""

    def __init__(self, credenciales):
        self._credenciales = credenciales
        self._conexion = None

    # ------------------------------------------------------------------ #
    # Conexión
    # ------------------------------------------------------------------ #
    def _obtener_conexion(self):
        """Abre la conexión la primera vez que se pide (perezosa)."""
        if self._credenciales is None:
            raise BaseDatosNoDisponible(
                "La aplicación no tiene configurado el usuario de base de datos "
                "para este perfil. Revise el archivo .env."
            )
        if self._conexion is None:
            c = self._credenciales
            try:
                self._conexion = mysql.connector.connect(
                    host=c.host,
                    port=c.puerto,
                    database=c.base,
                    user=c.usuario,
                    password=c.clave,
                    connection_timeout=c.tiempo_espera,
                    autocommit=True,
                    charset="utf8mb4",
                )
            except mysql.connector.Error as error:
                log.error("No se pudo conectar a MySQL como %s: %s", c.usuario, error)
                raise traducir(error) from error
        return self._conexion

    def cerrar(self):
        """Cierra la conexión si está abierta. Se puede llamar varias veces."""
        if self._conexion is not None:
            try:
                self._conexion.close()
            except mysql.connector.Error as error:
                # Si la base ya se cayó, cerrar también falla: solo se registra.
                log.warning("Error al cerrar la conexión: %s", error)
            finally:
                self._conexion = None

    # ------------------------------------------------------------------ #
    # Sentencias sueltas
    # ------------------------------------------------------------------ #
    def consultar(self, sql, parametros=()):
        """Ejecuta un SELECT preparado y devuelve una lista de diccionarios."""
        return _consultar(self._obtener_conexion(), sql, parametros)

    def consultar_uno(self, sql, parametros=()):
        """Ejecuta un SELECT preparado y devuelve la primera fila o ``None``."""
        filas = self.consultar(sql, parametros)
        return filas[0] if filas else None

    def ejecutar(self, sql, parametros=()):
        """Ejecuta un INSERT/UPDATE/DELETE preparado y devuelve las filas afectadas."""
        return _ejecutar(self._obtener_conexion(), sql, parametros)

    # ------------------------------------------------------------------ #
    # Transacciones
    # ------------------------------------------------------------------ #
    @contextmanager
    def transaccion(self):
        """Bloque transaccional: COMMIT al salir bien, ROLLBACK ante cualquier error.

        Uso::

            with bd.transaccion() as tx:
                tx.ejecutar("INSERT ...", (...))
                tx.ejecutar("INSERT ...", (...))

        Si dentro del bloque se lanza cualquier excepción (de la base, de una
        regla de negocio o un fallo forzado), se hace ROLLBACK y la excepción
        sigue su camino para que el controlador la muestre.
        """
        conexion = self._obtener_conexion()
        try:
            conexion.start_transaction()
        except mysql.connector.Error as error:
            raise traducir(error) from error

        tx = _Transaccion(conexion)
        try:
            yield tx
            conexion.commit()
            tx.estado_final = "COMMIT"
        except BaseException:
            try:
                conexion.rollback()
                tx.estado_final = "ROLLBACK"
            except mysql.connector.Error as error:
                # Si se perdió la conexión, MySQL descarta la transacción sola.
                log.error("Falló el ROLLBACK: %s", error)
            raise


class _Transaccion:
    """Envoltura que ejecuta sentencias sobre la conexión de la transacción."""

    def __init__(self, conexion):
        self._conexion = conexion
        self.estado_final = None

    def consultar(self, sql, parametros=()):
        return _consultar(self._conexion, sql, parametros)

    def consultar_uno(self, sql, parametros=()):
        filas = self.consultar(sql, parametros)
        return filas[0] if filas else None

    def ejecutar(self, sql, parametros=()):
        return _ejecutar(self._conexion, sql, parametros)


# ---------------------------------------------------------------------- #
# Funciones internas: aquí se abren y cierran los cursores.
# ---------------------------------------------------------------------- #
def _consultar(conexion, sql, parametros):
    cursor = None
    try:
        cursor = conexion.cursor(prepared=True)
        cursor.execute(sql, tuple(parametros))
        columnas = [descripcion[0] for descripcion in cursor.description]
        return [_a_diccionario(columnas, fila) for fila in cursor.fetchall()]
    except mysql.connector.Error as error:
        log.error("Error en SELECT: %s | SQL: %s", error, _resumen(sql))
        raise traducir(error) from error
    finally:
        _cerrar_cursor(cursor)


def _ejecutar(conexion, sql, parametros):
    cursor = None
    try:
        cursor = conexion.cursor(prepared=True)
        cursor.execute(sql, tuple(parametros))
        return cursor.rowcount
    except mysql.connector.Error as error:
        log.error("Error en sentencia: %s | SQL: %s", error, _resumen(sql))
        raise traducir(error) from error
    finally:
        _cerrar_cursor(cursor)


def _cerrar_cursor(cursor):
    if cursor is not None:
        try:
            cursor.close()
        except mysql.connector.Error as error:
            log.warning("Error al cerrar el cursor: %s", error)


def _a_diccionario(columnas, fila):
    """Convierte una fila en diccionario; decodifica bytes si el controlador los entrega."""
    valores = [
        valor.decode("utf-8") if isinstance(valor, (bytes, bytearray)) else valor
        for valor in fila
    ]
    return dict(zip(columnas, valores))


def _resumen(sql):
    """Primera línea útil del SQL, para el log (sin parámetros del usuario)."""
    return " ".join(sql.split())[:160]
