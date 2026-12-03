-- =====================================================================
-- Usuarios fijos de la aplicación web (requisito 7)
-- =====================================================================
-- Usan los roles definidos en vistas_esquema_5.sql:
--
--   * app_consulta  -> rol_conductor
--       Solo SELECT sobre las vistas v_coordinacion_envio y
--       v_detalle_direccion_paquete. Si intenta escribir (por ejemplo,
--       registrar una entrega), MySQL responde con el error 1142.
--
--   * app_operacion -> rol_administrador_operativo + rol_empresa + rol_admin
--       rol_administrador_operativo: lee todas las tablas, gestiona envíos y
--         destinatarios y asigna paquetes a envíos (UPDATE (envio) ON paquete).
--       rol_empresa: INSERT de paquetes (sin id ni envío) y SELECT sobre v_paquete.
--       rol_admin: INSERT y UPDATE sobre empresa.
--
-- Este archivo NO contiene contraseñas. Antes de correrlo, en la misma
-- sesión de MySQL (como root o un usuario con CREATE USER), defina:
--
   USE sistemaenvios; -- nombre de la BD que utilice en la conexion
   SET @clave_consulta  = 'la-clave-que-usted-escoja';
   SET @clave_operacion = 'otra-clave-que-usted-escoja';
   SET @host_app        = '127.0.0.1';   -- opcional; por defecto 'localhost'
--   SOURCE Scripts/usuarios_app_5.sql;
--
-- Las mismas claves se escriben en el archivo .env de la aplicación
-- (DB_CONSULTA_PASSWORD y DB_OPERACION_PASSWORD), que no se entrega.
--
-- Requiere haber corrido antes vistas_esquema_5.sql (crea los roles).
-- Las sentencias se arman con PREPARE porque CREATE USER no acepta
-- variables; QUOTE() escapa la clave.

SET @host_app = COALESCE(@host_app, 'localhost');

-- Usuario de consulta -> rol_conductor
SET @sql = CONCAT('DROP USER IF EXISTS ''app_consulta''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('CREATE USER ''app_consulta''@', QUOTE(@host_app),
                  ' IDENTIFIED BY ', QUOTE(@clave_consulta));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('GRANT ''rol_conductor'' TO ''app_consulta''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

-- Sin rol por defecto, el usuario entra sin permisos activos.
SET @sql = CONCAT('ALTER USER ''app_consulta''@', QUOTE(@host_app), ' DEFAULT ROLE ALL');
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

-- Usuario de operación -> rol_administrador_operativo + rol_empresa + rol_admin
SET @sql = CONCAT('DROP USER IF EXISTS ''app_operacion''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('CREATE USER ''app_operacion''@', QUOTE(@host_app),
                  ' IDENTIFIED BY ', QUOTE(@clave_operacion));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('GRANT ''rol_administrador_operativo'', ''rol_empresa'', ''rol_admin'' TO ''app_operacion''@',
                  QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('ALTER USER ''app_operacion''@', QUOTE(@host_app), ' DEFAULT ROLE ALL');
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

-- Borra las claves de la sesión.
SET @clave_consulta = NULL, @clave_operacion = NULL, @sql = NULL;

-- Verificación: debe mostrar los roles por defecto de cada usuario.
SELECT `user`, `host`, `default_role_user`, `default_role_host`
FROM mysql.default_roles
WHERE `user` IN ('app_consulta', 'app_operacion');
