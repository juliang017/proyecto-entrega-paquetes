CREATE OR REPLACE VIEW `v_paquete` AS
SELECT p.`empresa` AS `nit_empresa`,
       e.`id` AS `id_envio`,
       p.`id` AS `id_paquete`,
       p.`descripcion`,
       e.`fecha_solicitud`,
       e.`fecha_recorrido`,
       e.`fecha_entrega`,
       e.`estado`
FROM `paquete` p
LEFT JOIN `envio` e ON e.`id` = p.`envio`;

CREATE OR REPLACE VIEW `v_coordinacion_envio` AS
SELECT e.`id` AS `id_envio`,
       e.`fecha_solicitud`,
       e.`fecha_recorrido`,
       e.`fecha_entrega`,
       e.`estado` AS `estado_envio`,
       v.`placa`,
       v.`modelo`,
       v.`tipo_vehiculo`,
       v.`estado` AS `estado_vehiculo`,
       c.`num_licencia` AS `licencia_conductor`,
       r.`localidad`
FROM `envio` e
LEFT JOIN `vehiculo` v ON v.`placa` = e.`vehiculo`
LEFT JOIN `conductor` c ON c.`num_licencia` = v.`id_conductor`
LEFT JOIN `ruta` r ON r.`id_ruta` = e.`id_ruta`;

CREATE OR REPLACE VIEW `v_actualizar_envio` AS
SELECT `id` AS `id_envio`,
       `fecha_solicitud`,
       `estado`,
       `fecha_recorrido`,
       `fecha_entrega`
FROM `envio`;

CREATE OR REPLACE VIEW `v_detalle_direccion_paquete` AS
SELECT p.`id` AS `id_paquete`,
       e.`id` AS `id_envio`,
       p.`descripcion`,
       p.`es_fragil`,
       p.`observacion` AS `observacion_paquete`,
       e.`observacion` AS `observacion_envio`,
       tv.`nombre` AS `tipo_via`,
       dg.`numero_via`,
       dg.`letra_via`,
       dg.`es_bis`,
       cv.`nombre` AS `cuadrante_via`,
       dg.`numero_cruce`,
       dg.`letra_cruce`,
       cc.`nombre` AS `cuadrante_cruce`,
       dg.`numero_placa`,
       d.`agrupacion_edificio`,
       d.`tipo_destino`,
       d.`unidad_privada`,
       d.`localidad` AS `localidad_destino`
FROM `paquete` p
JOIN `direccion` d ON d.`id` = p.`direccion`
JOIN `direccion_general` dg ON dg.`abreviatura` = d.`direccion`
JOIN `tipo_via` tv ON tv.`abreviatura` = dg.`id_tipo_via`
LEFT JOIN `cuadrante_via` cv ON cv.`abreviatura` = dg.`id_cuadrante_via`
LEFT JOIN `cuadrante_via` cc ON cc.`abreviatura` = dg.`id_cuadrante_cruce`
LEFT JOIN `envio` e ON e.`id` = p.`envio`;

CREATE ROLE IF NOT EXISTS 'rol_empresa';
CREATE ROLE IF NOT EXISTS 'rol_conductor';
CREATE ROLE IF NOT EXISTS 'rol_administrador_operativo';

-- Los roles son generales y los permisos de MySQL no filtran filas por empresa
-- o conductor. Estas vistas y permisos no deben considerarse aislamiento entre
-- entidades; para ello se requiere una identidad vinculada a cada empresa/conductor.

-- Empresa: consulta paquetes/envios y puede registrar paquetes y destinatarios.
GRANT SELECT ON `v_paquete` TO 'rol_empresa';
GRANT SELECT ON `direccion` TO 'rol_empresa';
GRANT INSERT ON `paquete` TO 'rol_empresa';
GRANT INSERT ON `persona` TO 'rol_empresa';
GRANT INSERT ON `correo` TO 'rol_empresa';
GRANT INSERT ON `telefono` TO 'rol_empresa';

-- Conductor: consulta coordinacion y detalle de entregas.
-- No se concede UPDATE de envios ni contactos porque, sin vinculo cuenta-conductor,
-- el rol permitiria modificar datos de todos los conductores y envios.
GRANT SELECT ON `v_coordinacion_envio` TO 'rol_conductor';
GRANT SELECT ON `v_detalle_direccion_paquete` TO 'rol_conductor';

-- Administrador operativo: lectura de todas las tablas del esquema.
GRANT SELECT ON `persona` TO 'rol_administrador_operativo';
GRANT SELECT ON `correo` TO 'rol_administrador_operativo';
GRANT SELECT ON `telefono` TO 'rol_administrador_operativo';
GRANT SELECT ON `empresa` TO 'rol_administrador_operativo';
GRANT SELECT ON `tipo_documento` TO 'rol_administrador_operativo';
GRANT SELECT ON `categoria_licencia` TO 'rol_administrador_operativo';
GRANT SELECT ON `estado_envio` TO 'rol_administrador_operativo';
GRANT SELECT ON `marca_vehiculo` TO 'rol_administrador_operativo';
GRANT SELECT ON `estado_vehiculo` TO 'rol_administrador_operativo';
GRANT SELECT ON `tipo_vehiculo` TO 'rol_administrador_operativo';
GRANT SELECT ON `estado_conductor` TO 'rol_administrador_operativo';
GRANT SELECT ON `vehiculo` TO 'rol_administrador_operativo';
GRANT SELECT ON `conductor` TO 'rol_administrador_operativo';
GRANT SELECT ON `horario_conductor` TO 'rol_administrador_operativo';
GRANT SELECT ON `dia_conductor` TO 'rol_administrador_operativo';
GRANT SELECT ON `tipo_via` TO 'rol_administrador_operativo';
GRANT SELECT ON `cuadrante_via` TO 'rol_administrador_operativo';
GRANT SELECT ON `direccion_general` TO 'rol_administrador_operativo';
GRANT SELECT ON `direccion` TO 'rol_administrador_operativo';
GRANT SELECT ON `paquete` TO 'rol_administrador_operativo';
GRANT SELECT ON `envio` TO 'rol_administrador_operativo';
GRANT SELECT ON `agrupacion_edificio` TO 'rol_administrador_operativo';
GRANT SELECT ON `tipo_destino` TO 'rol_administrador_operativo';
GRANT SELECT ON `localidad` TO 'rol_administrador_operativo';
GRANT SELECT ON `ruta` TO 'rol_administrador_operativo';

-- Gestion de envios, destinatarios, estados de conductor/vehiculo y flota.
GRANT INSERT, UPDATE ON `envio` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE ON `persona` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE ON `correo` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE ON `telefono` TO 'rol_administrador_operativo';
GRANT UPDATE (`estado`) ON `conductor` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE ON `vehiculo` TO 'rol_administrador_operativo';

-- =====================================================================
-- Roles usados por la aplicación web (entrega final, requisito 7)
-- =====================================================================
-- La aplicación usa dos usuarios fijos (ver usuarios_app_5.sql):
--   * app_consulta  -> rol_consulta                 (solo lectura)
--   * app_operacion -> rol_administrador_operativo  (lectura y escritura)
-- Si el usuario de consulta intenta escribir, MySQL responde con el error
-- 1142 (command denied): lo rechaza la base, no solo la página.

-- Consulta: lee tablas y vistas, pero no los datos de contacto (correo,
-- telefono). No tiene INSERT, UPDATE ni DELETE sobre nada.
CREATE ROLE IF NOT EXISTS 'rol_consulta';

GRANT SELECT ON `persona` TO 'rol_consulta';
GRANT SELECT ON `empresa` TO 'rol_consulta';
GRANT SELECT ON `tipo_documento` TO 'rol_consulta';
GRANT SELECT ON `categoria_licencia` TO 'rol_consulta';
GRANT SELECT ON `estado_envio` TO 'rol_consulta';
GRANT SELECT ON `marca_vehiculo` TO 'rol_consulta';
GRANT SELECT ON `estado_vehiculo` TO 'rol_consulta';
GRANT SELECT ON `tipo_vehiculo` TO 'rol_consulta';
GRANT SELECT ON `estado_conductor` TO 'rol_consulta';
GRANT SELECT ON `vehiculo` TO 'rol_consulta';
GRANT SELECT ON `conductor` TO 'rol_consulta';
GRANT SELECT ON `horario_conductor` TO 'rol_consulta';
GRANT SELECT ON `dia_conductor` TO 'rol_consulta';
GRANT SELECT ON `tipo_via` TO 'rol_consulta';
GRANT SELECT ON `cuadrante_via` TO 'rol_consulta';
GRANT SELECT ON `direccion_general` TO 'rol_consulta';
GRANT SELECT ON `direccion` TO 'rol_consulta';
GRANT SELECT ON `paquete` TO 'rol_consulta';
GRANT SELECT ON `envio` TO 'rol_consulta';
GRANT SELECT ON `agrupacion_edificio` TO 'rol_consulta';
GRANT SELECT ON `tipo_destino` TO 'rol_consulta';
GRANT SELECT ON `localidad` TO 'rol_consulta';
GRANT SELECT ON `ruta` TO 'rol_consulta';
GRANT SELECT ON `v_paquete` TO 'rol_consulta';
GRANT SELECT ON `v_coordinacion_envio` TO 'rol_consulta';
GRANT SELECT ON `v_actualizar_envio` TO 'rol_consulta';
GRANT SELECT ON `v_detalle_direccion_paquete` TO 'rol_consulta';

-- Operación: permisos que la aplicación necesita además de los de arriba.
--   * empresa: INSERT, UPDATE y DELETE (formularios del requisito 8).
--   * persona: DELETE (el INSERT y UPDATE ya estaban concedidos).
--   * paquete: INSERT (transacción envío + paquetes del requisito 9).
--   * vistas: SELECT (pantalla del requisito 6).
-- Los ON DELETE CASCADE de correo y telefono los ejecuta InnoDB al borrar
-- la empresa o la persona.
GRANT INSERT, UPDATE, DELETE ON `empresa` TO 'rol_administrador_operativo';
GRANT DELETE ON `persona` TO 'rol_administrador_operativo';
GRANT INSERT ON `paquete` TO 'rol_administrador_operativo';
GRANT SELECT ON `v_paquete` TO 'rol_administrador_operativo';
GRANT SELECT ON `v_coordinacion_envio` TO 'rol_administrador_operativo';
GRANT SELECT ON `v_actualizar_envio` TO 'rol_administrador_operativo';
GRANT SELECT ON `v_detalle_direccion_paquete` TO 'rol_administrador_operativo';
