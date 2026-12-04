# Envío de paquetes · Cómo levantar el servidor

## Requisitos

- Python 3.10 o superior.
- MySQL Server 8.0.16 o superior.
- MySQL Workbench (o el cliente `mysql`).

## 1. Crear la base de datos

Conéctese a MySQL como `root` y cree la base:

```sql
CREATE DATABASE IF NOT EXISTS sistemaenvios CHARACTER SET utf8mb4;
```

Luego, en Workbench, abra cada uno de estos archivos de la carpeta `Scripts`,
agregue en la primera línea `USE sistemaenvios;` y ejecútelo completo con el
rayo (⚡), en este orden:

1. `Scripts/esquema_5.sql`
2. `Scripts/poblar_5.sql`
3. `Scripts/vistas_esquema_5.sql`

## 2. Crear los usuarios de la aplicación

Abra `Scripts/usuarios_app_5.sql` y pegue al inicio estas líneas, con las
claves que usted escoja:

```sql
USE sistemaenvios;
SET @clave_consulta  = 'clave-de-consulta';
SET @clave_operacion = 'clave-de-operacion';
SET @host_app        = '127.0.0.1';
```

Ejecute todo el contenido con el rayo (⚡). La consulta final debe mostrar 4
filas: una de `app_consulta` y tres de `app_operacion`. Cierre la pestaña
**sin guardar** el archivo, para que las claves no queden escritas.

## 3. Instalar las dependencias

En una terminal, desde la carpeta del proyecto (donde está `app.py`):

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS
pip install -r requirements.txt
```

## 4. Configurar el archivo `.env`

Copie `.env.example` como `.env` en la misma carpeta de `app.py`:

```bash
copy .env.example .env          # Windows
cp .env.example .env            # Linux / macOS
```

Abra `.env` y complete:

- `FLASK_SECRET_KEY`: el texto que imprime
  `python -c "import secrets; print(secrets.token_hex(32))"`.
- `DB_CONSULTA_PASSWORD` y `DB_OPERACION_PASSWORD`: las claves del paso 2.

El archivo `.env` no se entrega ni se sube al repositorio.

## 5. Levantar el servidor

```bash
python app.py
```

Abra <http://127.0.0.1:5000> en el navegador. Arriba a la derecha se escoge
el usuario: **Consulta** u **Operación**. Para detener el servidor, presione
Ctrl + C en la terminal.
