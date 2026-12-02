# Envío de paquetes · Aplicación web (Bases de Datos 26140)

Aplicación web en **Python + Flask** conectada a **MySQL 8** con el controlador
oficial `mysql-connector-python`. Sin ORM: todas las sentencias están escritas a
mano en `paqueteria/modelos/` y se ejecutan como **sentencias preparadas**.

## Requisitos previos

- Python 3.10 o superior (probado para 3.14).
- MySQL Server 8.0.16 o superior (los CHECK se hacen cumplir desde 8.0.16).
- Cliente `mysql` (o MySQL Workbench) para correr los scripts.

## 1. Crear la base de datos

Desde la raíz del proyecto, entre a MySQL como `root` (o un usuario con
permisos de administración):

```sql
CREATE DATABASE IF NOT EXISTS envios_paquetes CHARACTER SET utf8mb4;
USE envios_paquetes;
SOURCE Scripts/esquema_5.sql;
SOURCE Scripts/poblar_5.sql;
SOURCE Scripts/vistas_esquema_5.sql;

-- Usuarios de la aplicación: escoja las claves aquí, no se guardan en archivos.
SET @clave_consulta  = 'escriba-una-clave';
SET @clave_operacion = 'escriba-otra-clave';
SET @host_app        = 'localhost';
SOURCE Scripts/usuarios_app_5.sql;
```

En MySQL Workbench, abra cada archivo y ejecútelo completo (rayo) en ese orden;
para el último, ejecute antes las tres líneas `SET` en la misma pestaña.

> Si al abrir la página sale «La aplicación no pudo identificarse ante la base
> de datos», el servidor puede estar viendo la conexión como `127.0.0.1` y no
> como `localhost`. Repita el último paso con `SET @host_app = '%';`.

## 2. Instalar dependencias

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / macOS
source .venv/bin/activate

pip install -r requirements.txt
```

## 3. Configurar la conexión

Copie `.env.example` como `.env` y complete las claves que escogió en el paso 1:

```bash
copy .env.example .env      # Windows
cp .env.example .env        # Linux / macOS
```

El archivo `.env` no se entrega ni se sube a git. La cadena de conexión y las
contraseñas no están en el código.

## 4. Levantar el servidor

```bash
python app.py
```

Abra <http://127.0.0.1:5000>. En la parte superior derecha se escoge el
usuario: **Consulta** u **Operación**. La página de inicio muestra con qué
usuario de MySQL y qué roles está conectada.

## 5. Demostración de inyección SQL

```bash
python pruebas/demo_inyeccion_sql.py
```

Imprime la misma búsqueda armada por concatenación (devuelve todos los
paquetes con la entrada `' OR '1'='1`) y como sentencia preparada (no devuelve
nada). Este archivo no es parte del producto.

## Estructura (MVC)

```
app.py                        Punto de entrada
paqueteria/
  __init__.py                 Fábrica de Flask, manejadores de error, filtros
  config.py                   Lee .env (variables de entorno)
  errores.py                  Excepciones con mensaje para el negocio
  sesion.py                   Perfil escogido, conexión por petición, CSRF
  datos/                      CAPA DE DATOS (único módulo que habla con MySQL)
    conexion.py               Conexión, cursores preparados, transacciones
    traductor_errores.py      Errores de MySQL -> mensajes del negocio
  modelos/                    MODELO: SQL escrito a mano, una función por consulta
  controladores/              CONTROLADOR: rutas de Flask (blueprints)
  templates/                  VISTA: plantillas Jinja2
  static/estilos.css
pruebas/demo_inyeccion_sql.py Demostración del requisito 10 (fuera del producto)
Scripts/                      esquema, poblar, vistas y roles, consultas, pruebas, usuarios
```

## Dónde está cada requisito

| # | Requisito | Pantalla | Código |
|---|-----------|----------|--------|
| 1 | Conexión y capa de datos | Inicio (muestra usuario, roles; avisa si la base no responde) | `datos/conexion.py`, `config.py` |
| 2 | Búsqueda | Búsqueda | `modelos/busqueda.py` |
| 3 | Reportes | Reportes | `modelos/reportes.py` (consultas 3, 4 y 5 de `Consultas_5.sql`) |
| 4 | Detalle | Detalle → Ver envíos → envío | `modelos/detalle.py` |
| 5 | Alertas | Alertas | `modelos/alertas.py` |
| 6 | Vista | Coordinación (vista) | `modelos/coordinacion.py` lee `v_coordinacion_envio` |
| 7 | Dos roles | Selector de usuario | `config.py`, `sesion.py`, `Scripts/vistas_esquema_5.sql`, `Scripts/usuarios_app_5.sql` |
| 8 | Formularios y excepciones | Empresas, Personas | `modelos/empresa.py`, `modelos/persona.py`, `datos/traductor_errores.py` |
| 9 | Transacción | Registrar envío | `modelos/envio.py` |
| 10 | Inyección SQL | — | Todos los cursores con `prepared=True`; `pruebas/demo_inyeccion_sql.py` |

## Guion de pruebas para la sustentación

1. **Base caída**: detenga el servicio de MySQL y recargue cualquier página:
   aparece «La base de datos no responde…» y la aplicación sigue en pie.
2. **Rol de consulta rechazado**: con el usuario *Consulta*, en Empresas intente
   registrar una empresa. La base responde con error 1142 y la página dice que
   el usuario no tiene permiso.
3. **UNIQUE**: con *Operación*, registre la razón social `Empresa 1` con NIT
   `900000099-9`.
4. **CHECK**: registre el NIT `123` con cualquier razón social.
5. **Foránea**: elimine `Empresa 1` (tiene paquetes). Eliminar `Empresa 9` sí
   funciona (no tiene paquetes) y la página dice «Filas afectadas: 1».
6. **Transacción con COMMIT**: en Registrar envío escoja `RUTA-01 · Bosa`,
   vehículo `ABC005` (Disponible, conductor Activo), costo `12000` y un paquete
   de 2 kg con una dirección del grupo **Bosa**.
7. **Fallo a la mitad**: repita el paso 6 con dos paquetes y marque
   «Forzar un fallo». Los conteos de `envio` y `paquete` quedan iguales.
   También falla de forma natural si el segundo paquete va a otra localidad
   (lo rechaza el trigger del esquema).
8. **Regla del negocio de la aplicación**: escoja el vehículo `ABC003`
   (Mantenimiento) o `ABC004` (conductor Suspendido).

Para dejar los datos como al inicio, vuelva a correr `Scripts/poblar_5.sql`.
