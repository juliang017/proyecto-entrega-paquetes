use `sistemaenvios`;

DELETE FROM `paquete`;
DELETE FROM `envio`;
DELETE FROM `dia_conductor`;
DELETE FROM `horario_conductor`;
DELETE FROM `vehiculo`;
DELETE FROM `conductor`;
DELETE FROM `telefono`;
DELETE FROM `correo`;
DELETE FROM `direccion`;
DELETE FROM `direccion_general`;
DELETE FROM `agrupacion_edificio`;
DELETE FROM `ruta`;
DELETE FROM `persona`;
DELETE FROM `empresa`;
DELETE FROM `estado_envio`;
DELETE FROM `estado_vehiculo`;
DELETE FROM `estado_conductor`;
DELETE FROM `tipo_vehiculo`;
DELETE FROM `marca_vehiculo`;
DELETE FROM `categoria_licencia`;
DELETE FROM `tipo_documento`;
DELETE FROM `tipo_via`;
DELETE FROM `cuadrante_via`;
DELETE FROM `localidad`;
DELETE FROM `tipo_destino`;

INSERT INTO `tipo_documento` (`abreviatura`, `tipo_documento`) VALUES
  ('CC', 'Cedula de ciudadania'),
  ('CE', 'Cedula de extranjeria'),
  ('TI', 'Tarjeta de identidad'),
  ('PP', 'Pasaporte'),
  ('PEP', 'Permiso especial de permanencia');

INSERT INTO `categoria_licencia` (`categoria`) VALUES
  ('A1'), ('A2'), ('B1'), ('B2'), ('C1'), ('C2');

INSERT INTO `estado_conductor` (`estado`) VALUES
  ('Activo'), ('Inactivo'), ('Suspendido'), ('Vacaciones'), ('Incapacitado');

INSERT INTO `estado_envio` (`estado`) VALUES
  ('Pendiente'), ('Recogido'), ('En tránsito'), ('Entregado'), ('Cancelado');

INSERT INTO `estado_vehiculo` (`estado`) VALUES
  ('Disponible'), ('En ruta'), ('Mantenimiento'), ('Inactivo'), ('Reservado');

INSERT INTO `marca_vehiculo` (`marca`) VALUES
  ('Chevrolet'), ('Renault'), ('Mazda'), ('Toyota'), ('Nissan');

INSERT INTO `tipo_vehiculo` (`tipo`, `capacidad_vehiculo`) VALUES
  ('Bicicleta', 10),
  ('Motocicleta', 30),
  ('Automovil', 200),
  ('Furgoneta', 800),
  ('Camion', 3000);

INSERT INTO `tipo_via` (`abreviatura`, `nombre`) VALUES
  ('CL', 'Calle'), ('KR', 'Carrera'), ('AV', 'Avenida'), ('AC', 'Avenida Calle'),
  ('AK', 'Avenida Carrera'), ('DG', 'Diagonal'), ('TV', 'Transversal'),
  ('CQ', 'Circular'), ('AU', 'Autopista'), ('TR', 'Troncal'), ('VT', 'Variante');

INSERT INTO `cuadrante_via` (`abreviatura`, `nombre`) VALUES
  ('N', 'Norte'), ('S', 'Sur'), ('E', 'Este'), ('O', 'Oeste'), ('C', 'Centro');

INSERT INTO `localidad` (`nombre`) VALUES
  ('Usaquén'), ('Chapinero'), ('Santa Fe'), ('Kennedy'), ('Fontibón'),
  ('Engativá'), ('Suba'), ('Teusaquillo'), ('Puente Aranda'), ('Bosa'),
  ('Ciudad Bolívar');

INSERT INTO `tipo_destino` (`tipo`) VALUES
  ('Casa'), ('Apartamento'), ('Oficina'), ('Local comercial'), ('Bodega');

INSERT INTO `ruta` (`id_ruta`, `localidad`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 11
),
localidad_numerada AS (
  SELECT `nombre`, ROW_NUMBER() OVER (ORDER BY `nombre`) AS n
  FROM `localidad`
)
SELECT CONCAT('RUTA-', LPAD(seq.n, 2, '0')), localidad_numerada.`nombre`
FROM seq
JOIN localidad_numerada ON localidad_numerada.n = seq.n;

INSERT INTO `agrupacion_edificio` (`edificio`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 22
)
SELECT CONCAT('Edificio ', n) FROM seq;

INSERT INTO `direccion_general`
  (`abreviatura`, `id_tipo_via`, `numero_via`, `letra_via`, `es_bis`,
   `id_cuadrante_via`, `numero_cruce`, `letra_cruce`, `numero_placa`,
   `localidad`, `id_cuadrante_cruce`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 22
),
localidad_numerada AS (
  SELECT `nombre`, ROW_NUMBER() OVER (ORDER BY `nombre`) AS n
  FROM `localidad`
)
SELECT CONCAT('DIR-', LPAD(seq.n, 2, '0')),
       ELT(MOD(seq.n, 11) + 1, 'AC', 'AK', 'AV', 'CL', 'CQ', 'DG', 'KR', 'TR', 'TV', 'VT', 'AU'),
       CAST(seq.n * 3 AS CHAR),
       NULL,
       MOD(seq.n, 3) = 0,
       ELT(MOD(seq.n, 5) + 1, 'N', 'S', 'E', 'O', 'C'),
       CAST(seq.n * 2 + 1 AS CHAR),
       NULL,
       LPAD(seq.n, 2, '0'),
       localidad_numerada.`nombre`,
       ELT(MOD(seq.n + 1, 5) + 1, 'N', 'S', 'E', 'O', 'C')
FROM seq
JOIN localidad_numerada ON localidad_numerada.n = MOD(seq.n, 11) + 1;

INSERT INTO `direccion`
  (`direccion`, `agrupacion_edificio`, `tipo_destino`, `unidad_privada`, `localidad`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 22
),
localidad_numerada AS (
  SELECT `nombre`, ROW_NUMBER() OVER (ORDER BY `nombre`) AS n
  FROM `localidad`
)
SELECT CONCAT('DIR-', LPAD(seq.n, 2, '0')),
       CONCAT('Edificio ', seq.n),
       ELT(MOD(seq.n, 5) + 1, 'Apartamento', 'Bodega', 'Casa', 'Local comercial', 'Oficina'),
       CONCAT('Unidad ', 100 + seq.n),
       localidad_numerada.`nombre`
FROM seq
JOIN localidad_numerada ON localidad_numerada.n = MOD(seq.n, 11) + 1;

INSERT INTO `persona`
  (`num_documento`, `primer_nombre`, `segundo_nombre`, `primer_apellido`,
   `segundo_apellido`, `tipo_documento`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 35
)
SELECT CAST(1000000000 + n AS CHAR),
       CONCAT('Nombre ', n),
       CASE WHEN MOD(n, 2) = 0 THEN CONCAT('Segundo ', n) END,
       CONCAT('Apellido ', n),
       CASE WHEN MOD(n, 3) = 0 THEN CONCAT('Apellido2 ', n) END,
       ELT(MOD(n, 5) + 1, 'CC', 'CC', 'CC', 'CE', 'PP')
FROM seq;

INSERT INTO `empresa` (`nit`, `razon_social`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 9
)
SELECT CONCAT(LPAD(900000000 + n, 9, '0'), '-', MOD(n, 10)),
       CONCAT('Empresa ', n)
FROM seq;

INSERT INTO `correo` (`correo`, `id_persona`, `nit_empresa`, `es_principal`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 35
)
SELECT CONCAT('persona', n, '@correo.com'), CAST(1000000000 + n AS CHAR), NULL, TRUE
FROM seq;

INSERT INTO `correo` (`correo`, `id_persona`, `nit_empresa`, `es_principal`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 9
)
SELECT CONCAT('contacto', n, '@empresa.com'), NULL,
       CONCAT(LPAD(900000000 + n, 9, '0'), '-', MOD(n, 10)), TRUE
FROM seq;

INSERT INTO `telefono` (`telefono`, `id_persona`, `nit_empresa`, `es_principal`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 35
)
SELECT CONCAT('300', LPAD(n, 7, '0')), CAST(1000000000 + n AS CHAR), NULL, TRUE
FROM seq;

INSERT INTO `telefono` (`telefono`, `id_persona`, `nit_empresa`, `es_principal`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 9
)
SELECT CONCAT('601', LPAD(n, 7, '0')), NULL,
       CONCAT(LPAD(900000000 + n, 9, '0'), '-', MOD(n, 10)), TRUE
FROM seq;

INSERT INTO `conductor` (`num_licencia`, `estado`, `categoria_licencia`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 8
)
SELECT CAST(1000000000 + n AS CHAR),
       ELT(MOD(n, 5) + 1, 'Activo', 'Activo', 'Activo', 'Inactivo', 'Suspendido'),
       ELT(MOD(n, 5) + 1, 'A2', 'B1', 'B2', 'C1', 'C2')
FROM seq;

INSERT INTO `vehiculo`
  (`placa`, `modelo`, `tipo_vehiculo`, `marca_vehiculo`, `id_conductor`, `estado`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 8
)
SELECT CONCAT('ABC', LPAD(n, 3, '0')),
       2015 + n,
       ELT(MOD(n, 5) + 1, 'Automovil', 'Bicicleta', 'Camion', 'Furgoneta', 'Motocicleta'),
       ELT(MOD(n, 5) + 1, 'Chevrolet', 'Mazda', 'Nissan', 'Renault', 'Toyota'),
       CAST(1000000000 + n AS CHAR),
       ELT(MOD(n, 5) + 1, 'Disponible', 'En ruta', 'Inactivo', 'Mantenimiento', 'Reservado')
FROM seq;

INSERT INTO `horario_conductor` (`id_jornada`, `hora_inicio`, `hora_fin`, `id_conductor`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 8
)
SELECT CONCAT('JOR-', LPAD(n, 2, '0')),
       ADDTIME('06:00:00', SEC_TO_TIME(MOD(n, 3) * 7200)),
       ADDTIME('14:00:00', SEC_TO_TIME(MOD(n, 3) * 7200)),
       CAST(1000000000 + n AS CHAR)
FROM seq;

INSERT INTO `dia_conductor` (`id_jornada`, `dia`)
WITH RECURSIVE jornadas(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM jornadas WHERE n < 8
),
dias AS (
  SELECT 'Lunes' AS dia
  UNION ALL SELECT 'Miércoles'
  UNION ALL SELECT 'Viernes'
)
SELECT CONCAT('JOR-', LPAD(jornadas.n, 2, '0')), dias.dia
FROM jornadas
CROSS JOIN dias;

-- Tablas de hechos: 35 envios historicos + 40 paquetes.
INSERT INTO `envio`
  (`fecha_solicitud`, `fecha_recorrido`, `fecha_entrega`, `costo`,
   `observacion`, `estado`, `vehiculo`, `id_ruta`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 35
),
hechos AS (
  SELECT n,
         ELT(MOD(n, 5) + 1, 'Pendiente', 'Recogido', 'En tránsito', 'Entregado', 'Cancelado') AS estado,
         DATE_ADD(
           DATE_ADD('2026-10-01 08:00:00', INTERVAL n DAY),
           INTERVAL IF(MOD(n, 2) = 0, 7, 0) HOUR
         ) AS fecha_solicitud
  FROM seq
)
SELECT hechos.fecha_solicitud,
       CASE WHEN hechos.estado IN ('Recogido', 'En tránsito', 'Entregado')
            THEN DATE_ADD(hechos.fecha_solicitud, INTERVAL 2 HOUR) END,
       CASE WHEN hechos.estado = 'Entregado'
            THEN DATE_ADD(hechos.fecha_solicitud, INTERVAL 32 HOUR) END,
       5000 + MOD(hechos.n, 10) * 1500,
       CONCAT('Observación ', hechos.n),
       hechos.estado,
       (
         SELECT v.`placa`
         FROM `vehiculo` v
         JOIN `tipo_vehiculo` tv ON tv.`tipo` = v.`tipo_vehiculo`
         WHERE tv.`capacidad_vehiculo` >=
               0.5 + MOD(hechos.n, 12) * 1.25
               + IF(hechos.n <= 5, 0.5 + MOD(hechos.n + 35, 12) * 1.25, 0)
         ORDER BY
           (v.`placa` = CONCAT('ABC', LPAD(MOD(hechos.n, 8) + 1, 3, '0'))) DESC,
           tv.`capacidad_vehiculo`,
           v.`placa`
         LIMIT 1
       ),
       (
         SELECT r.`id_ruta`
         FROM `ruta` r
         JOIN `direccion` d ON d.`localidad` = r.`localidad`
         WHERE d.`direccion` = CONCAT('DIR-', LPAD(MOD(hechos.n, 22) + 1, 2, '0'))
       )
FROM hechos;

INSERT INTO `paquete`
  (`descripcion`, `observacion`, `peso`, `es_fragil`, `empresa`,
   `destinatario`, `direccion`, `envio`)
WITH RECURSIVE seq(n) AS (
  SELECT 1
  UNION ALL
  SELECT n + 1 FROM seq WHERE n < 40
)
SELECT CONCAT('Paquete ', seq.n),
       CONCAT('Observación ', seq.n),
       ROUND(0.5 + MOD(seq.n, 12) * 1.25, 2),
       MOD(seq.n, 4) = 0,
       CONCAT(LPAD(900000000 + MOD(seq.n, 8) + 1, 9, '0'), '-',
              MOD(MOD(seq.n, 8) + 1, 10)),
       CAST(1000000000 + 9 + MOD(seq.n, 27) AS CHAR),
       (
         SELECT d.`id`
         FROM `direccion` d
         WHERE d.`direccion` = CONCAT('DIR-', LPAD(MOD(MOD(seq.n - 1, 35) + 1, 22) + 1, 2, '0'))
       ),
       (
         SELECT e.`id`
         FROM `envio` e
         WHERE e.`observacion` = CONCAT('Observación ', MOD(seq.n - 1, 35) + 1)
       )
FROM seq;

-- Envios recientes: ayer y hoy.
INSERT INTO `envio`
  (`fecha_solicitud`, `fecha_recorrido`, `costo`, `observacion`, `estado`, `vehiculo`, `id_ruta`)
VALUES
  (DATE_ADD(CURRENT_DATE - INTERVAL 1 DAY, INTERVAL 9 HOUR),
   DATE_ADD(CURRENT_DATE - INTERVAL 1 DAY, INTERVAL 10 HOUR),
   12000, 'Envío ayer 1', 'Entregado', 'ABC001', 'RUTA-02'),
  (DATE_ADD(CURRENT_DATE - INTERVAL 1 DAY, INTERVAL 14 HOUR) + INTERVAL 30 MINUTE,
   DATE_ADD(CURRENT_DATE - INTERVAL 1 DAY, INTERVAL 15 HOUR) + INTERVAL 30 MINUTE,
   25000, 'Envío ayer 2', 'Entregado', 'ABC001', 'RUTA-02'),
  (DATE_ADD(CURRENT_DATE, INTERVAL 14 HOUR),
   NULL, 18000, 'Envío programado hoy', 'Pendiente', 'ABC001', 'RUTA-02');

INSERT INTO `paquete`
  (`descripcion`, `observacion`, `peso`, `es_fragil`, `empresa`,
   `destinatario`, `direccion`, `envio`)
SELECT 'Paquete urgente hoy',
       'Entregar en portería',
       4.50,
       FALSE,
       '900000001-1',
       '1000000010',
       d.`id`,
       e.`id`
FROM `direccion` d
JOIN `envio` e ON e.`observacion` = 'Envío programado hoy'
WHERE d.`direccion` = 'DIR-01';

SELECT 'agrupacion_edificio' AS `tabla`, COUNT(*) AS `filas` FROM `agrupacion_edificio`
UNION ALL SELECT 'categoria_licencia', COUNT(*) FROM `categoria_licencia`
UNION ALL SELECT 'conductor', COUNT(*) FROM `conductor`
UNION ALL SELECT 'correo', COUNT(*) FROM `correo`
UNION ALL SELECT 'cuadrante_via', COUNT(*) FROM `cuadrante_via`
UNION ALL SELECT 'dia_conductor', COUNT(*) FROM `dia_conductor`
UNION ALL SELECT 'direccion', COUNT(*) FROM `direccion`
UNION ALL SELECT 'direccion_general', COUNT(*) FROM `direccion_general`
UNION ALL SELECT 'empresa', COUNT(*) FROM `empresa`
UNION ALL SELECT 'envio', COUNT(*) FROM `envio`
UNION ALL SELECT 'estado_conductor', COUNT(*) FROM `estado_conductor`
UNION ALL SELECT 'estado_envio', COUNT(*) FROM `estado_envio`
UNION ALL SELECT 'estado_vehiculo', COUNT(*) FROM `estado_vehiculo`
UNION ALL SELECT 'horario_conductor', COUNT(*) FROM `horario_conductor`
UNION ALL SELECT 'localidad', COUNT(*) FROM `localidad`
UNION ALL SELECT 'marca_vehiculo', COUNT(*) FROM `marca_vehiculo`
UNION ALL SELECT 'paquete', COUNT(*) FROM `paquete`
UNION ALL SELECT 'persona', COUNT(*) FROM `persona`
UNION ALL SELECT 'ruta', COUNT(*) FROM `ruta`
UNION ALL SELECT 'telefono', COUNT(*) FROM `telefono`
UNION ALL SELECT 'tipo_destino', COUNT(*) FROM `tipo_destino`
UNION ALL SELECT 'tipo_documento', COUNT(*) FROM `tipo_documento`
UNION ALL SELECT 'tipo_vehiculo', COUNT(*) FROM `tipo_vehiculo`
UNION ALL SELECT 'tipo_via', COUNT(*) FROM `tipo_via`
UNION ALL SELECT 'vehiculo', COUNT(*) FROM `vehiculo`;
