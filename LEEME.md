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
nada). Usa el usuario de operación, porque `rol_conductor` no puede leer las
tablas de la búsqueda. Este archivo no es parte del producto.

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

## Roles de la base (Scripts/vistas_esquema_5.sql)

La aplicación usa solo los roles definidos en `vistas_esquema_5.sql`:

| Perfil en la página | Usuario MySQL | Roles | Qué puede hacer |
|---------------------|---------------|-------|-----------------|
| Consulta | `app_consulta` | `rol_conductor` | Solo SELECT sobre `v_coordinacion_envio` y `v_detalle_direccion_paquete` |
| Operación | `app_operacion` | `rol_administrador_operativo` + `rol_empresa` + `rol_admin` | SELECT sobre todas las tablas, gestión de envíos y destinatarios, asignar paquetes a envíos; INSERT de paquetes y SELECT sobre `v_paquete` (rol_empresa); INSERT y UPDATE de empresas (rol_admin) |

Al archivo solo se le agregó una línea, `GRANT DELETE ON persona TO
rol_administrador_operativo`, porque ningún rol tenía DELETE y el requisito 8
lo pide.

`rol_empresa` solo puede insertar algunas columnas de `paquete` (no `id` ni
`envio`). Por eso, al registrar un envío, cada paquete se inserta sin envío y
luego se asigna con `UPDATE paquete SET envio`, que es el permiso de
`rol_administrador_operativo`. Todo dentro de la misma transacción.

Cada perfil ve un menú distinto. Si el perfil de consulta entra por la URL a
una pantalla de operación, MySQL rechaza el SELECT (error 1142) y la página lo
explica.

## Dónde está cada requisito

| # | Requisito | Pantalla (perfil) | Código |
|---|-----------|-------------------|--------|
| 1 | Conexión y capa de datos | Inicio (ambos): usuario y roles activos; avisa si la base no responde | `datos/conexion.py`, `config.py` |
| 2 | Búsqueda | Búsqueda (operación) | `modelos/busqueda.py` |
| 3 | Reportes | Reportes (operación) | `modelos/reportes.py` (consultas 3, 4 y 5 de `Consultas_5.sql`) |
| 4 | Detalle | Detalle → Ver envíos → envío (operación) | `modelos/detalle.py` |
| 5 | Alertas | Alertas (operación) | `modelos/alertas.py` |
| 6 | Vistas | Coordinación y Entregas (consulta); Paquetes por empresa (operación) | `modelos/vistas.py` |
| 7 | Dos roles | Selector de usuario; botón «Registrar entrega» | `config.py`, `sesion.py`, `Scripts/usuarios_app_5.sql` |
| 8 | Formularios y excepciones | Empresas, Personas, Registrar entrega, Registrar envío (operación) | `modelos/empresa.py`, `modelos/persona.py`, `modelos/envio.py`, `datos/traductor_errores.py` |
| 9 | Transacción | Registrar envío (operación) | `modelos/envio.py` |
| 10 | Inyección SQL | — | Todos los cursores con `prepared=True`; `pruebas/demo_inyeccion_sql.py` |

## Guion de pruebas para la sustentación

1. **Base caída**: detenga el servicio de MySQL y recargue cualquier página:
   aparece «La base de datos no responde…» y la aplicación sigue en pie.
2. **Rol de consulta rechazado**: con el usuario *Consulta*, en Coordinación
   pulse «Registrar entrega» en un envío Recogido o En tránsito. MySQL responde
   con el error 1142 (rol_conductor no tiene UPDATE sobre envio) y la página
   dice que el usuario no tiene permiso. Con *Operación*, el mismo botón en el
   detalle del envío funciona y dice «Filas afectadas: 1».
3. **CHECK y UNIQUE en empresas**: con *Operación*, en Empresas registre el
   NIT `123` (lo rechaza `empresa_nit_check`) y luego la razón social
   `Empresa 1` con NIT `900000099-9` (UNIQUE). Con NIT `900000099-9` y razón
   social `Empresa 99` queda registrada: «Filas afectadas: 1».
4. **INSERT + UNIQUE en personas**: en Personas registre el documento
   `2000000001` con el teléfono `3000000001` (ya existe). La base lo rechaza
   por UNIQUE y no queda nada guardado. Con el teléfono `3009999999` queda
   registrada: «persona 1, correo 1, teléfono 1».
5. **UPDATE**: edite el nombre de esa persona: «Filas afectadas: 1».
6. **DELETE + foránea**: elimine `1000000010` (es destinatario de paquetes):
   la llave foránea lo impide. Eliminar la persona creada en el paso 4 sí
   funciona: «Filas afectadas: 1».
7. **CHECK en la transacción**: en Registrar envío escriba el costo `-100`: lo rechaza
   `envio_costo_check` y la transacción hace ROLLBACK.
8. **Transacción con COMMIT**: en Registrar envío escoja `RUTA-01 · Bosa`,
   vehículo `ABC005` (Disponible, conductor Activo), costo `12000` y un paquete
   de 2 kg con una dirección del grupo **Bosa**.
9. **Fallo a la mitad**: repita el paso 8 con dos paquetes y marque
   «Forzar un fallo». Los conteos de `envio` y `paquete` quedan iguales.
   También falla de forma natural si el segundo paquete va a otra localidad:
   el trigger `trg_validar_paquete_envio_update` rechaza la asignación.
10. **Regla del negocio de la aplicación**: escoja el vehículo `ABC003`
   (Mantenimiento) o `ABC004` (conductor Suspendido).

Para dejar los datos como al inicio, vuelva a correr `Scripts/poblar_5.sql`.
