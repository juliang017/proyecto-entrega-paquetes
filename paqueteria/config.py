"""Configuración externa de la aplicación.

Requisito 1 y reglas técnicas: la cadena de conexión y las contraseñas NO
están en el código. Se leen de variables de entorno, que pueden venir de un
archivo ``.env`` (no se entrega; ver ``.env.example``).

Cada perfil de la página (consulta u operación) se conecta a MySQL con un
usuario distinto. Los permisos reales los dan los roles definidos en
Scripts/vistas_esquema_5.sql, no la aplicación:

* consulta  -> ``app_consulta``  con ``rol_conductor``.
* operación -> ``app_operacion`` con ``rol_administrador_operativo``,
  ``rol_empresa`` y ``rol_admin``.
"""

import os
import secrets
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

# Perfiles que se pueden escoger en la página. La clave es la que se guarda
# en la sesión; el prefijo indica qué variables de entorno usa.
PERFILES = {
    "consulta": {
        "nombre": "Consulta",
        "descripcion": (
            "Conductor (rol_conductor): solo lee las vistas de coordinación y de "
            "direcciones de entrega. La base rechaza cualquier escritura."
        ),
        "prefijo_entorno": "DB_CONSULTA",
    },
    "operacion": {
        "nombre": "Operación",
        "descripcion": (
            "Administrador (rol_administrador_operativo + rol_empresa + rol_admin): "
            "lee todas las tablas, gestiona envíos, paquetes, destinatarios y empresas."
        ),
        "prefijo_entorno": "DB_OPERACION",
    },
}

PERFIL_POR_DEFECTO = "consulta"


@dataclass(frozen=True)
class Credenciales:
    """Datos para abrir una conexión con un usuario de MySQL."""

    host: str
    puerto: int
    base: str
    usuario: str
    clave: str
    tiempo_espera: int


@dataclass(frozen=True)
class Configuracion:
    """Valores de configuración leídos una sola vez del entorno."""

    clave_secreta: str
    host: str
    puerto: int
    base: str
    tiempo_espera: int

    def credenciales(self, perfil):
        """Devuelve las credenciales del perfil, o None si faltan en el entorno."""
        if perfil not in PERFILES:
            raise ValueError(f"Perfil desconocido: {perfil}")
        prefijo = PERFILES[perfil]["prefijo_entorno"]
        usuario = os.getenv(f"{prefijo}_USER")
        clave = os.getenv(f"{prefijo}_PASSWORD")
        if not usuario or clave is None:
            return None
        return Credenciales(
            host=self.host,
            puerto=self.puerto,
            base=self.base,
            usuario=usuario,
            clave=clave,
            tiempo_espera=self.tiempo_espera,
        )


@lru_cache(maxsize=1)
def obtener_configuracion():
    """Carga ``.env`` (si existe) y arma la configuración.

    Se cachea para no leer el entorno en cada petición.
    """
    load_dotenv()
    clave_secreta = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
    return Configuracion(
        clave_secreta=clave_secreta,
        host=os.getenv("DB_HOST", "localhost"),
        puerto=int(os.getenv("DB_PORT", "3306")),
        base=os.getenv("DB_NAME", "envios_paquetes"),
        # Segundos que se espera a la base antes de decir que no responde.
        tiempo_espera=int(os.getenv("DB_CONNECT_TIMEOUT", "5")),
    )
