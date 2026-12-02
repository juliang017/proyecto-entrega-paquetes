-- =====================================================================
-- Usuarios fijos de la aplicación web (requisito 7)
-- =====================================================================
-- Este archivo NO contiene contraseñas. Antes de correrlo, en la misma
-- sesión de MySQL (como root o un usuario con CREATE USER), defina:
--
--   USE envios_paquetes;
--   SET @clave_consulta  = 'la-clave-que-usted-escoja';
--   SET @clave_operacion = 'otra-clave-que-usted-escoja';
--   SET @host_app        = 'localhost';   -- opcional; por defecto 'localhost'
--   SOURCE Scripts/usuarios_app_5.sql;
--
-- Las mismas claves se escriben en el archivo .env de la aplicación
-- (DB_CONSULTA_PASSWORD y DB_OPERACION_PASSWORD), que no se entrega.
--
-- Requiere haber corrido antes vistas_esquema_5.sql (crea los roles).
-- Las sentencias se arman con PREPARE porque CREATE USER no acepta
-- variables; QUOTE() escapa la clave.

SET @host_app = COALESCE(@host_app, 'localhost');

-- Usuario de consulta -> rol_consulta
SET @sql = CONCAT('DROP USER IF EXISTS ''app_consulta''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('CREATE USER ''app_consulta''@', QUOTE(@host_app),
                  ' IDENTIFIED BY ', QUOTE(@clave_consulta));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('GRANT ''rol_consulta'' TO ''app_consulta''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

-- Sin rol por defecto, el usuario entra sin permisos activos.
SET @sql = CONCAT('ALTER USER ''app_consulta''@', QUOTE(@host_app), ' DEFAULT ROLE ''rol_consulta''');
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

-- Usuario de operación -> rol_administrador_operativo
SET @sql = CONCAT('DROP USER IF EXISTS ''app_operacion''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('CREATE USER ''app_operacion''@', QUOTE(@host_app),
                  ' IDENTIFIED BY ', QUOTE(@clave_operacion));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('GRANT ''rol_administrador_operativo'' TO ''app_operacion''@', QUOTE(@host_app));
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

SET @sql = CONCAT('ALTER USER ''app_operacion''@', QUOTE(@host_app),
                  ' DEFAULT ROLE ''rol_administrador_operativo''');
PREPARE sentencia FROM @sql; EXECUTE sentencia; DEALLOCATE PREPARE sentencia;

-- Borra las claves de la sesión.
SET @clave_consulta = NULL, @clave_operacion = NULL, @sql = NULL;

-- Verificación: debe mostrar el rol de cada usuario.
SELECT `user`, `host`, `default_role_user`, `default_role_host`
FROM mysql.default_roles
WHERE `user` IN ('app_consulta', 'app_operacion');
