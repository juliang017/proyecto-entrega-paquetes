-- PRIMARY KEY
INSERT INTO persona (num_documento, primer_nombre, primer_apellido, tipo_documento)
VALUES ('1000000001', 'Nombre repetido', 'Apellido repetido', 'CC');

-- FOREIGN KEY: el destinatario no existe en persona
INSERT INTO paquete (peso, es_fragil, empresa, destinatario, direccion, envio)
VALUES (1.5, false, '900000001-1', '9999999999', 2, 1);

-- UNIQUE
INSERT INTO empresa (nit, razon_social)
VALUES ('900000099-9', 'Empresa 1');

-- NOT NULL
INSERT INTO persona (num_documento, primer_nombre, primer_apellido, tipo_documento)
VALUES ('1000000099', NULL, 'Apellido 99', 'CC');

-- CHECK: costo negativo
INSERT INTO envio (fecha_solicitud, costo, estado, vehiculo, id_ruta)
VALUES ('2026-11-21', -100, 'Pendiente', 'ABC001', 'RUTA-01');

-- CHECK: formato del NIT
INSERT INTO empresa (nit, razon_social)
VALUES ('123', 'Empresa con NIT malo');

-- TRIGGER: la localidad del paquete no coincide con la de la ruta del envio
INSERT INTO paquete (peso, es_fragil, empresa, destinatario, direccion, envio)
VALUES (1, false, '900000001-1', '1000000009', 1, 1);

-- TRIGGER: el peso supera la capacidad del vehiculo (envio 8 va en bicicleta, 10 kg)
INSERT INTO paquete (peso, es_fragil, empresa, destinatario, direccion, envio)
VALUES (11, false, '900000001-1', '1000000009', 9, 8);


-- UPDATE con conteo previo (cambio permanente; para resetear, re-correr poblar_5.sql)

SELECT COUNT(*) AS pendientes_antes FROM envio WHERE estado = 'Pendiente';
SELECT COUNT(*) AS recogidos_antes  FROM envio WHERE estado = 'Recogido';

UPDATE envio
SET estado = 'Recogido',
    fecha_recorrido = fecha_solicitud + INTERVAL 2 HOUR
WHERE estado = 'Pendiente';

SELECT COUNT(*) AS pendientes_despues FROM envio WHERE estado = 'Pendiente';
SELECT COUNT(*) AS recogidos_despues  FROM envio WHERE estado = 'Recogido';


-- DELETE del padre rechazado por la FK (correr solo, debe fallar)

DELETE FROM empresa WHERE nit = '900000001-1';


-- Borrado correcto con ROLLBACK (correr el bloque completo junto)

BEGIN;

SELECT (SELECT COUNT(*) FROM empresa)  AS empresas_antes,
       (SELECT COUNT(*) FROM paquete)  AS paquetes_antes,
       (SELECT COUNT(*) FROM correo)   AS correos_antes,
       (SELECT COUNT(*) FROM telefono) AS telefonos_antes;

DELETE FROM paquete WHERE empresa = '900000001-1';   -- primero los hijos
DELETE FROM empresa WHERE nit     = '900000001-1';   -- luego el padre (correo y telefono caen por CASCADE)

SELECT (SELECT COUNT(*) FROM empresa)  AS empresas_durante,
       (SELECT COUNT(*) FROM paquete)  AS paquetes_durante,
       (SELECT COUNT(*) FROM correo)   AS correos_durante,
       (SELECT COUNT(*) FROM telefono) AS telefonos_durante;

ROLLBACK;

SELECT (SELECT COUNT(*) FROM empresa)  AS empresas_despues,
       (SELECT COUNT(*) FROM paquete)  AS paquetes_despues,
       (SELECT COUNT(*) FROM correo)   AS correos_despues,
       (SELECT COUNT(*) FROM telefono) AS telefonos_despues;