SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `paquete`;
DROP TABLE IF EXISTS `envio`;
DROP TABLE IF EXISTS `direccion`;
DROP TABLE IF EXISTS `direccion_general`;
DROP TABLE IF EXISTS `dia_conductor`;
DROP TABLE IF EXISTS `horario_conductor`;
DROP TABLE IF EXISTS `vehiculo`;
DROP TABLE IF EXISTS `conductor`;
DROP TABLE IF EXISTS `telefono`;
DROP TABLE IF EXISTS `correo`;
DROP TABLE IF EXISTS `persona`;
DROP TABLE IF EXISTS `empresa`;
DROP TABLE IF EXISTS `ruta`;
DROP TABLE IF EXISTS `agrupacion_edificio`;
DROP TABLE IF EXISTS `tipo_destino`;
DROP TABLE IF EXISTS `localidad`;
DROP TABLE IF EXISTS `estado_envio`;
DROP TABLE IF EXISTS `estado_vehiculo`;
DROP TABLE IF EXISTS `estado_conductor`;
DROP TABLE IF EXISTS `tipo_vehiculo`;
DROP TABLE IF EXISTS `marca_vehiculo`;
DROP TABLE IF EXISTS `categoria_licencia`;
DROP TABLE IF EXISTS `tipo_documento`;
DROP TABLE IF EXISTS `tipo_via`;
DROP TABLE IF EXISTS `cuadrante_via`;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE `persona` (
  `num_documento` VARCHAR(10) PRIMARY KEY,
  `primer_nombre` VARCHAR(50) NOT NULL,
  `segundo_nombre` VARCHAR(50),
  `primer_apellido` VARCHAR(50) NOT NULL,
  `segundo_apellido` VARCHAR(50),
  `tipo_documento` VARCHAR(3) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `correo` (
  `correo` VARCHAR(320) PRIMARY KEY,
  `id_persona` VARCHAR(10),
  `nit_empresa` VARCHAR(11),
  `es_principal` BOOLEAN NOT NULL,
  CONSTRAINT `chk_correo_exclusivo` CHECK (
    (`id_persona` IS NOT NULL AND `nit_empresa` IS NULL) OR
    (`id_persona` IS NULL AND `nit_empresa` IS NOT NULL)
  )
) ENGINE=InnoDB;

CREATE TABLE `telefono` (
  `id` CHAR(36) NOT NULL DEFAULT (UUID()) PRIMARY KEY,
  `telefono` VARCHAR(10) UNIQUE NOT NULL,
  `id_persona` VARCHAR(10),
  `nit_empresa` VARCHAR(11),
  `es_principal` BOOLEAN,
  CONSTRAINT `chk_telefono_exclusivo` CHECK (
    (`id_persona` IS NOT NULL AND `nit_empresa` IS NULL) OR
    (`id_persona` IS NULL AND `nit_empresa` IS NOT NULL)
  )
) ENGINE=InnoDB;

CREATE TABLE `empresa` (
  `nit` VARCHAR(11) PRIMARY KEY,
  `razon_social` VARCHAR(255) UNIQUE NOT NULL,
  CONSTRAINT `empresa_nit_check` CHECK (
    CHAR_LENGTH(`nit`) = 11
    AND SUBSTRING(`nit`, 10, 1) = '-'
    AND SUBSTRING(`nit`, 1, 9) REGEXP '^[0-9]{9}$'
    AND SUBSTRING(`nit`, 11, 1) REGEXP '^[0-9]$'
  )
) ENGINE=InnoDB;

CREATE TABLE `tipo_documento` (
  `abreviatura` VARCHAR(3) PRIMARY KEY,
  `tipo_documento` VARCHAR(50) UNIQUE NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `categoria_licencia` (
  `categoria` VARCHAR(2) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `estado_envio` (
  `estado` VARCHAR(30) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `marca_vehiculo` (
  `marca` VARCHAR(25) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `estado_vehiculo` (
  `estado` VARCHAR(25) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `tipo_vehiculo` (
  `tipo` VARCHAR(25) PRIMARY KEY,
  `capacidad_vehiculo` INT NOT NULL,
  CONSTRAINT `chk_capacidad_vehiculo` CHECK (`capacidad_vehiculo` > 0)
) ENGINE=InnoDB;

CREATE TABLE `estado_conductor` (
  `estado` VARCHAR(25) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `vehiculo` (
  `placa` VARCHAR(6) PRIMARY KEY,
  `modelo` INT,
  `tipo_vehiculo` VARCHAR(25) NOT NULL,
  `marca_vehiculo` VARCHAR(25) NOT NULL,
  `id_conductor` VARCHAR(10),
  `estado` VARCHAR(25) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `conductor` (
  `num_licencia` VARCHAR(10) PRIMARY KEY,
  `estado` VARCHAR(25) NOT NULL,
  `categoria_licencia` VARCHAR(2) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `horario_conductor` (
  `id_jornada` VARCHAR(10) PRIMARY KEY,
  `hora_inicio` TIME NOT NULL,
  `hora_fin` TIME NOT NULL,
  `id_conductor` VARCHAR(10) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `dia_conductor` (
  `id_jornada` VARCHAR(10) NOT NULL,
  `dia` VARCHAR(10) NOT NULL,
  PRIMARY KEY (`id_jornada`, `dia`)
) ENGINE=InnoDB;

CREATE TABLE `tipo_via` (
  `abreviatura` VARCHAR(5) PRIMARY KEY,
  `nombre` VARCHAR(20) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `cuadrante_via` (
  `abreviatura` VARCHAR(5) PRIMARY KEY,
  `nombre` VARCHAR(10) COMMENT 'Ej: Sur, Este, Norte'
) ENGINE=InnoDB;

CREATE TABLE `direccion_general` (
  `abreviatura` VARCHAR(50) PRIMARY KEY,
  `id_tipo_via` VARCHAR(5) NOT NULL,
  `numero_via` VARCHAR(5) NOT NULL,
  `letra_via` VARCHAR(1),
  `es_bis` BOOLEAN DEFAULT FALSE,
  `id_cuadrante_via` VARCHAR(5),
  `numero_cruce` VARCHAR(5) NOT NULL,
  `id_cuadrante_cruce` VARCHAR(5),
  `letra_cruce` VARCHAR(5),
  `numero_placa` VARCHAR(5),
  `localidad` VARCHAR(50) NOT NULL,
  CONSTRAINT `direccion_general_cuadrantes_distintos_check` CHECK (
    `id_cuadrante_via` IS NULL
    OR `id_cuadrante_cruce` IS NULL
    OR `id_cuadrante_via` <> `id_cuadrante_cruce`
  )
) ENGINE=InnoDB;

CREATE TABLE `direccion` (
  `id` CHAR(36) NOT NULL DEFAULT (UUID()) PRIMARY KEY,
  `direccion` VARCHAR(50) NOT NULL,
  `agrupacion_edificio` VARCHAR(80) NOT NULL,
  `tipo_destino` VARCHAR(30) NOT NULL,
  `unidad_privada` VARCHAR(30) NOT NULL,
  `localidad` VARCHAR(50) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE `paquete` (
  `id` CHAR(36) NOT NULL DEFAULT (UUID()) PRIMARY KEY,
  `descripcion` VARCHAR(100),
  `observacion` VARCHAR(100),
  `peso` DECIMAL(10,2) NOT NULL,
  `es_fragil` BOOLEAN NOT NULL,
  `empresa` VARCHAR(11) NOT NULL,
  `destinatario` VARCHAR(10) NOT NULL,
  `direccion` CHAR(36) NOT NULL,
  `envio` CHAR(36),
  CONSTRAINT `paquete_peso_check` CHECK (`peso` >= 0)
) ENGINE=InnoDB;

CREATE TABLE `envio` (
  `id` CHAR(36) NOT NULL DEFAULT (UUID()) PRIMARY KEY,
  `fecha_entrega` DATETIME,
  `fecha_solicitud` DATETIME NOT NULL,
  `fecha_recorrido` DATETIME,
  `costo` INT NOT NULL,
  `observacion` VARCHAR(100),
  `estado` VARCHAR(30) NOT NULL,
  `vehiculo` VARCHAR(6) NOT NULL,
  `id_ruta` VARCHAR(10) NOT NULL,
  CONSTRAINT `envio_fecha_entrega_check` CHECK (
    `fecha_entrega` IS NULL OR `fecha_entrega` >= `fecha_solicitud`
  ),
  CONSTRAINT `envio_fecha_recorrido_check` CHECK (
    `fecha_recorrido` IS NULL OR `fecha_recorrido` >= `fecha_solicitud`
  ),
  CONSTRAINT `envio_costo_check` CHECK (`costo` >= 0),
  CONSTRAINT `envio_fecha_entrega_recorrido_check` CHECK (
    `fecha_entrega` IS NULL OR `fecha_recorrido` IS NULL
    OR `fecha_entrega` >= `fecha_recorrido`
  )
) ENGINE=InnoDB;

CREATE TABLE `agrupacion_edificio` (
  `edificio` VARCHAR(80) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `tipo_destino` (
  `tipo` VARCHAR(30) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `localidad` (
  `nombre` VARCHAR(50) PRIMARY KEY
) ENGINE=InnoDB;

CREATE TABLE `ruta` (
  `id_ruta` VARCHAR(10) PRIMARY KEY,
  `localidad` VARCHAR(50) UNIQUE
) ENGINE=InnoDB;

ALTER TABLE `persona`
  ADD CONSTRAINT `fk_persona_tipo_documento`
  FOREIGN KEY (`tipo_documento`) REFERENCES `tipo_documento` (`abreviatura`);

ALTER TABLE `vehiculo`
  ADD CONSTRAINT `fk_vehiculo_tipo`
    FOREIGN KEY (`tipo_vehiculo`) REFERENCES `tipo_vehiculo` (`tipo`),
  ADD CONSTRAINT `fk_vehiculo_marca`
    FOREIGN KEY (`marca_vehiculo`) REFERENCES `marca_vehiculo` (`marca`),
  ADD CONSTRAINT `fk_vehiculo_conductor`
    FOREIGN KEY (`id_conductor`) REFERENCES `conductor` (`num_licencia`),
  ADD CONSTRAINT `fk_vehiculo_estado`
    FOREIGN KEY (`estado`) REFERENCES `estado_vehiculo` (`estado`);

ALTER TABLE `conductor`
  ADD CONSTRAINT `fk_conductor_persona`
    FOREIGN KEY (`num_licencia`) REFERENCES `persona` (`num_documento`),
  ADD CONSTRAINT `fk_conductor_estado`
    FOREIGN KEY (`estado`) REFERENCES `estado_conductor` (`estado`),
  ADD CONSTRAINT `fk_conductor_categoria`
    FOREIGN KEY (`categoria_licencia`) REFERENCES `categoria_licencia` (`categoria`);

ALTER TABLE `direccion_general`
  ADD CONSTRAINT `fk_direccion_general_tipo_via`
    FOREIGN KEY (`id_tipo_via`) REFERENCES `tipo_via` (`abreviatura`),
  ADD CONSTRAINT `fk_direccion_general_cuadrante_via`
    FOREIGN KEY (`id_cuadrante_via`) REFERENCES `cuadrante_via` (`abreviatura`),
  ADD CONSTRAINT `fk_direccion_general_cuadrante_cruce`
    FOREIGN KEY (`id_cuadrante_cruce`) REFERENCES `cuadrante_via` (`abreviatura`),
  ADD CONSTRAINT `fk_direccion_general_localidad`
    FOREIGN KEY (`localidad`) REFERENCES `localidad` (`nombre`);

ALTER TABLE `direccion`
  ADD CONSTRAINT `fk_direccion_general`
    FOREIGN KEY (`direccion`) REFERENCES `direccion_general` (`abreviatura`),
  ADD CONSTRAINT `fk_direccion_agrupacion`
    FOREIGN KEY (`agrupacion_edificio`) REFERENCES `agrupacion_edificio` (`edificio`),
  ADD CONSTRAINT `fk_direccion_tipo_destino`
    FOREIGN KEY (`tipo_destino`) REFERENCES `tipo_destino` (`tipo`),
  ADD CONSTRAINT `fk_direccion_localidad`
    FOREIGN KEY (`localidad`) REFERENCES `localidad` (`nombre`);

ALTER TABLE `paquete`
  ADD CONSTRAINT `fk_paquete_empresa`
    FOREIGN KEY (`empresa`) REFERENCES `empresa` (`nit`),
  ADD CONSTRAINT `fk_paquete_destinatario`
    FOREIGN KEY (`destinatario`) REFERENCES `persona` (`num_documento`),
  ADD CONSTRAINT `fk_paquete_direccion`
    FOREIGN KEY (`direccion`) REFERENCES `direccion` (`id`),
  ADD CONSTRAINT `fk_paquete_envio`
    FOREIGN KEY (`envio`) REFERENCES `envio` (`id`);

ALTER TABLE `envio`
  ADD CONSTRAINT `fk_envio_estado`
    FOREIGN KEY (`estado`) REFERENCES `estado_envio` (`estado`),
  ADD CONSTRAINT `fk_envio_vehiculo`
    FOREIGN KEY (`vehiculo`) REFERENCES `vehiculo` (`placa`),
  ADD CONSTRAINT `fk_envio_ruta`
    FOREIGN KEY (`id_ruta`) REFERENCES `ruta` (`id_ruta`);

ALTER TABLE `ruta`
  ADD CONSTRAINT `fk_ruta_localidad`
  FOREIGN KEY (`localidad`) REFERENCES `localidad` (`nombre`);

ALTER TABLE `correo`
  ADD CONSTRAINT `fk_correo_persona`
    FOREIGN KEY (`id_persona`) REFERENCES `persona` (`num_documento`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_correo_empresa`
    FOREIGN KEY (`nit_empresa`) REFERENCES `empresa` (`nit`) ON DELETE CASCADE;

ALTER TABLE `telefono`
  ADD CONSTRAINT `fk_telefono_persona`
    FOREIGN KEY (`id_persona`) REFERENCES `persona` (`num_documento`) ON DELETE CASCADE,
  ADD CONSTRAINT `fk_telefono_empresa`
    FOREIGN KEY (`nit_empresa`) REFERENCES `empresa` (`nit`) ON DELETE CASCADE;

ALTER TABLE `horario_conductor`
  ADD CONSTRAINT `fk_horario_conductor`
  FOREIGN KEY (`id_conductor`) REFERENCES `conductor` (`num_licencia`) ON DELETE CASCADE;

ALTER TABLE `dia_conductor`
  ADD CONSTRAINT `fk_dia_horario`
  FOREIGN KEY (`id_jornada`) REFERENCES `horario_conductor` (`id_jornada`) ON DELETE CASCADE;

DELIMITER $$

DROP TRIGGER IF EXISTS `trg_validar_paquete_envio_insert`$$
CREATE TRIGGER `trg_validar_paquete_envio_insert`
BEFORE INSERT ON `paquete`
FOR EACH ROW
BEGIN
  DECLARE capacidad_vehiculo_envio INT DEFAULT NULL;
  DECLARE localidad_ruta_envio VARCHAR(50) DEFAULT NULL;
  DECLARE localidad_direccion_paquete VARCHAR(50) DEFAULT NULL;
  DECLARE peso_otros_paquetes DECIMAL(12,2) DEFAULT 0;

  IF NEW.`envio` IS NOT NULL THEN
    SELECT tv.`capacidad_vehiculo`, r.`localidad`
      INTO capacidad_vehiculo_envio, localidad_ruta_envio
    FROM `envio` e
    JOIN `vehiculo` v ON v.`placa` = e.`vehiculo`
    JOIN `tipo_vehiculo` tv ON tv.`tipo` = v.`tipo_vehiculo`
    JOIN `ruta` r ON r.`id_ruta` = e.`id_ruta`
    WHERE e.`id` = NEW.`envio`;

    SELECT d.`localidad`
      INTO localidad_direccion_paquete
    FROM `direccion` d
    WHERE d.`id` = NEW.`direccion`;

    IF capacidad_vehiculo_envio IS NULL OR localidad_ruta_envio IS NULL
       OR localidad_direccion_paquete IS NULL THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'No se pudo encontrar el envío, su ruta o la dirección del paquete';
    END IF;

    IF localidad_direccion_paquete <> localidad_ruta_envio THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'La localidad del paquete no coincide con la localidad de la ruta del envío';
    END IF;

    SELECT COALESCE(SUM(p.`peso`), 0)
      INTO peso_otros_paquetes
    FROM `paquete` p
    WHERE p.`envio` = NEW.`envio`
      AND p.`id` <> NEW.`id`;

    IF peso_otros_paquetes + NEW.`peso` > capacidad_vehiculo_envio THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El peso total de los paquetes supera la capacidad del vehículo del envío';
    END IF;
  END IF;
END$$

DROP TRIGGER IF EXISTS `trg_validar_paquete_envio_update`$$
CREATE TRIGGER `trg_validar_paquete_envio_update`
BEFORE UPDATE ON `paquete`
FOR EACH ROW
BEGIN
  DECLARE capacidad_vehiculo_envio INT DEFAULT NULL;
  DECLARE localidad_ruta_envio VARCHAR(50) DEFAULT NULL;
  DECLARE localidad_direccion_paquete VARCHAR(50) DEFAULT NULL;
  DECLARE peso_otros_paquetes DECIMAL(12,2) DEFAULT 0;

  IF NEW.`envio` IS NOT NULL THEN
    SELECT tv.`capacidad_vehiculo`, r.`localidad`
      INTO capacidad_vehiculo_envio, localidad_ruta_envio
    FROM `envio` e
    JOIN `vehiculo` v ON v.`placa` = e.`vehiculo`
    JOIN `tipo_vehiculo` tv ON tv.`tipo` = v.`tipo_vehiculo`
    JOIN `ruta` r ON r.`id_ruta` = e.`id_ruta`
    WHERE e.`id` = NEW.`envio`;

    SELECT d.`localidad`
      INTO localidad_direccion_paquete
    FROM `direccion` d
    WHERE d.`id` = NEW.`direccion`;

    IF capacidad_vehiculo_envio IS NULL OR localidad_ruta_envio IS NULL
       OR localidad_direccion_paquete IS NULL THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'No se pudo encontrar el envío, su ruta o la dirección del paquete';
    END IF;

    IF localidad_direccion_paquete <> localidad_ruta_envio THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'La localidad del paquete no coincide con la localidad de la ruta del envío';
    END IF;

    SELECT COALESCE(SUM(p.`peso`), 0)
      INTO peso_otros_paquetes
    FROM `paquete` p
    WHERE p.`envio` = NEW.`envio`
      AND p.`id` <> OLD.`id`;

    IF peso_otros_paquetes + NEW.`peso` > capacidad_vehiculo_envio THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El peso total de los paquetes supera la capacidad del vehículo del envío';
    END IF;
  END IF;
END$$

DROP TRIGGER IF EXISTS `trg_estado_final_envio`$$
CREATE TRIGGER `trg_estado_final_envio`
BEFORE UPDATE ON `envio`
FOR EACH ROW
BEGIN
  IF OLD.`estado` = 'Entregado'
     AND NEW.`estado` <> OLD.`estado` THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'No se puede cambiar el estado de un envío que ya fue entregado';
  END IF;
END$$

DROP TRIGGER IF EXISTS `trg_validar_mantenimiento_vehiculo`$$
CREATE TRIGGER `trg_validar_mantenimiento_vehiculo`
BEFORE UPDATE ON `vehiculo`
FOR EACH ROW
BEGIN
  IF NEW.`estado` = 'Mantenimiento'
     AND EXISTS (
       SELECT 1
       FROM `envio`
       WHERE `vehiculo` = NEW.`placa`
         AND `estado` IN ('Pendiente', 'Recogido', 'En tránsito')
     ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'No se puede pasar a mantenimiento un vehículo con envíos activos';
  END IF;
END$$

DROP TRIGGER IF EXISTS `trg_validar_vehiculo_envio_insert`$$
CREATE TRIGGER `trg_validar_vehiculo_envio_insert`
BEFORE INSERT ON `envio`
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1
    FROM `vehiculo` v
    LEFT JOIN `conductor` c ON c.`num_licencia` = v.`id_conductor`
    WHERE v.`placa` = NEW.`vehiculo`
      AND (
        v.`estado` = 'Mantenimiento'
        OR c.`estado` IS NULL
        OR c.`estado` <> 'Activo'
      )
  ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'No se puede asignar el envío: el vehículo está en mantenimiento o su conductor no está activo';
  END IF;
END$$

DROP TRIGGER IF EXISTS `trg_validar_vehiculo_envio_update`$$
CREATE TRIGGER `trg_validar_vehiculo_envio_update`
BEFORE UPDATE ON `envio`
FOR EACH ROW
BEGIN
  IF EXISTS (
    SELECT 1
    FROM `vehiculo` v
    LEFT JOIN `conductor` c ON c.`num_licencia` = v.`id_conductor`
    WHERE v.`placa` = NEW.`vehiculo`
      AND (
        v.`estado` = 'Mantenimiento'
        OR c.`estado` IS NULL
        OR c.`estado` <> 'Activo'
      )
  ) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'No se puede asignar el envío: el vehículo está en mantenimiento o su conductor no está activo';
  END IF;
END$$

DROP TRIGGER IF EXISTS `trg_estado_conductor_estado_envios`$$
CREATE TRIGGER `trg_estado_conductor_estado_envios`
BEFORE UPDATE ON `conductor`
FOR EACH ROW
BEGIN
  IF NEW.`estado` IN ('Suspendido', 'Vacaciones') THEN
    IF EXISTS (
      SELECT 1
      FROM `vehiculo` v
      JOIN `envio` e ON e.`vehiculo` = v.`placa`
      WHERE v.`id_conductor` = NEW.`num_licencia`
        AND e.`estado` <> 'Entregado'
    ) THEN
      SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT =
          'No se puede suspender o poner de vacaciones al conductor mientras tenga envíos no entregados';
    END IF;
  END IF;
END$$

DELIMITER ;
