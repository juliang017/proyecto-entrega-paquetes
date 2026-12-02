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
CREATE ROLE IF NOT EXISTS 'rol_admin';


-- Empresa: consulta paquetes/envios y puede registrar paquetes y destinatarios.
GRANT SELECT ON `v_paquete` TO 'rol_empresa';
GRANT SELECT ON `direccion` TO 'rol_empresa';
GRANT INSERT (`descripcion`, `observacion`, `peso`, `es_fragil`,
              `empresa`, `destinatario`, `direccion`)
  ON `paquete` TO 'rol_empresa';
GRANT INSERT ON `persona` TO 'rol_empresa';
GRANT INSERT ON `correo` TO 'rol_empresa';
GRANT INSERT ON `telefono` TO 'rol_empresa';
GRANT INSERT, UPDATE ON `direccion_general` TO 'rol_empresa';
GRANT INSERT, UPDATE ON `direccion`         TO 'rol_empresa';

-- Conductor: consulta coordinacion y detalle de entregas.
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
GRANT UPDATE (`envio`) ON `paquete` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE ON `vehiculo` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE ON `horario_conductor` TO 'rol_administrador_operativo';
GRANT INSERT, UPDATE  ON `dia_conductor`     TO 'rol_administrador_operativo';

--
GRANT INSERT, UPDATE ON `empresa` TO `rol_admin`;
GRANT INSERT, UPDATE ON `conductor` TO `rol_admin`;
GRANT INSERT, UPDATE ON `vehiculo` TO `rol_admin`;

-- Entrega final (requisito 8): ningún rol tenía DELETE. El administrador
-- operativo puede eliminar destinatarios; si la persona tiene paquetes o es
-- conductor, la llave foránea lo impide. Su correo y teléfono caen por CASCADE.
GRANT DELETE ON `persona` TO 'rol_administrador_operativo';
