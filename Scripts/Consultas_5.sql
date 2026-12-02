
-- 1.
-- Pregunta: ¿Qué envíos están en estado 'Pendiente' o 'Recogido' y tienen un costo superior a $10.000?
-- Resultado: 8 filas (envíos id: 5, 6, 15, 16, 25, 26, 35, 38).
-- Qué veo: Hay 8 envíos de alto valor (entre $12.500 y $18.000) que aún están pendientes por salir o recién recogidos.
-- Qué significa: Son los despachos activos que representan mayor ingreso en curso y mayor riesgo económico si sufren retrasos.
-- Qué decido: Priorizar la asignación de ruta inmediata para estos 8 envíos antes que los despachos de menor tarifa.
SELECT id, id_ruta, estado, costo
FROM envio
WHERE costo > 10000
  AND (estado = 'Pendiente' OR estado = 'Recogido');


-- 2.
-- Pregunta: ¿Cuáles son los cinco envíos más costosos?
-- Resultado: 5 filas (envíos id: 37 con $25.000; 9, 19 y 29 empatados en $18.500; y 38 con $18.000).
-- Qué veo: El envío 37 lidera con $25.000, seguido por un empate triple en $18.500 (envíos 9, 19 y 29) y el envío 38 en $18.000.
-- Qué significa: Los servicios de mayor facturación se concentran en tarifas entre $18.000 y $25.000, con varios envíos igualando el segundo lugar.
-- Qué decido: Revisar las rutas y tipos de carga de estos 5 envíos para ofrecer planes tarifarios corporativos recurrentes a esos clientes.
SELECT id, id_ruta, estado, costo
FROM envio
ORDER BY costo DESC, id ASC
LIMIT 5;


-- 3.
-- Pregunta: ¿Cuántos envíos se han realizado por cada ruta y cuántos vehículos distintos las han cubierto?
-- Resultado: 11 filas (de RUTA-01 a RUTA-11; RUTA-02 lidera con 6 envíos y 4 vehículos distintos).
-- Qué veo: RUTA-02 tiene la mayor demanda con 6 envíos operados por 4 placas diferentes, mientras las demás rutas tienen entre 3 y 4 envíos.
-- Qué significa: La asignación de flota está distribuida entre varios vehículos por ruta, pero RUTA-02 concentra un 50 % más de viajes que el promedio.
-- Qué decido: Asignar un vehículo fijo adicional en horario pico para RUTA-02 y evitar tiempos muertos por rotación de placas.
SELECT id_ruta,
       COUNT(*) AS total_envios,
       COUNT(DISTINCT vehiculo) AS vehiculos_distintos
FROM envio
GROUP BY id_ruta
ORDER BY total_envios DESC, id_ruta ASC;


-- 4.
-- Pregunta: ¿Qué empresas tienen más de un paquete pendiente de envío?
-- Resultado: 1 fila (Empresa 1 - NIT 900000001-1 con 2 paquetes pendientes).
-- Qué veo: Únicamente Empresa 1 acumula más de un paquete en estado 'Pendiente' (2 paquetes); las demás empresas tienen máximo 1.
-- Qué significa: Empresa 1 presenta una acumulación puntual de pedidos sin despachar frente al resto de clientes corporativos.
-- Qué decido: Consolidar ambos paquetes de Empresa 1 en un solo despacho unificado hoy para reducir costos operativos de recogida.
SELECT emp.nit,
       emp.razon_social,
       COUNT(p.id) AS paquetes_pendientes
FROM paquete p
INNER JOIN envio e ON e.id = p.envio
INNER JOIN empresa emp ON emp.nit = p.empresa
WHERE e.estado = 'Pendiente'
GROUP BY emp.nit, emp.razon_social
HAVING COUNT(p.id) > 1;


-- 5.
-- Pregunta: ¿Qué porcentaje del total de envíos ya fueron entregados?
-- Denominador: Total de envíos registrados en la tabla envio (COUNT(*) = 38).
-- Resultado: 1 fila (total_envios = 38, envios_entregados = 9, porcentaje_entregados = 23.68 %).
-- Qué veo: Solo 9 de los 38 envíos registrados han completado su entrega, lo que equivale al 23.68 % del total.
-- Qué significa: Más de tres cuartas partes de los envíos siguen en estados previos ('Pendiente', 'Recogido', 'En tránsito') o cancelados.
-- Qué decido: Hacer una revisión de los envíos estancados en 'En tránsito' y 'Recogido' para acelerar el cierre de entregas y elevar la tasa por encima del 50 %.
SELECT COUNT(*) AS total_envios,
       COUNT(CASE WHEN estado = 'Entregado' THEN 1 END) AS envios_entregados,
       ROUND(COUNT(CASE WHEN estado = 'Entregado' THEN 1 END) * 100.0 / NULLIF(COUNT(*), 0), 2) AS porcentaje_entregados
FROM envio;


-- 6. 
-- Pregunta: ¿Cuál es el nombre y teléfono principal de los destinatarios de paquetes que se encuentran en tránsito?
-- Resultado: 8 filas (8 paquetes asociados a los 7 envíos en estado 'En tránsito', cada uno con su teléfono principal).
-- Qué veo: Existen 8 paquetes actualmente en ruta hacia sus destinatarios, todos con un único número de contacto principal validado.
-- Qué significa: Contamos con información de contacto directa y sin duplicados para coordinar la recepción de toda la mercancía que está en calle.
-- Qué decido: Contactar a los destinatarios cuando sea necesario para coordinar la recepción de los paquetes y evitar entregas fallidas.
SELECT p.id AS id_paquete,
       p.descripcion,
       CONCAT(per.primer_nombre, ' ', per.primer_apellido) AS destinatario,
       t.telefono
FROM paquete AS p
INNER JOIN envio AS e
        ON e.id = p.envio
INNER JOIN persona AS per
        ON per.num_documento = p.destinatario
INNER JOIN telefono AS t
        ON t.id_persona = per.num_documento
WHERE e.estado LIKE 'En tr%'
  AND t.es_principal = TRUE;


-- 7.
-- Pregunta: ¿Cuántos envíos entregados tiene cada conductor, incluyendo aquellos que no tienen ninguno?
-- Resultado: 8 filas (Nombre 7 Apellido 7 aparece con 0 envíos entregados; 5 conductores tienen 1 y 2 conductores tienen 2).
-- Qué veo: De los 8 conductores registrados, Nombre 7 Apellido 7 (1000000007) figura con 0 entregas completadas, mientras Nombre 1 y Nombre 4 lideran con 2 cada uno.
-- Qué significa: Hay un desbalance en el cierre de entregas entre conductores y un conductor activo sin entregas finalizadas registradas.
-- Qué decido: Verificar si el conductor 1000000007 tiene envíos retenidos sin cerrar en sistema y redistribuirle rutas de entrega inmediata.
SELECT c.num_licencia,
       CONCAT(per.primer_nombre, ' ', per.primer_apellido) AS conductor,
       COUNT(e.id) AS envios_entregados
FROM conductor c
INNER JOIN persona per ON per.num_documento = c.num_licencia
LEFT JOIN vehiculo v ON v.id_conductor = c.num_licencia
LEFT JOIN envio e ON e.vehiculo = v.placa AND e.estado = 'Entregado'
GROUP BY c.num_licencia, per.primer_nombre, per.primer_apellido
ORDER BY envios_entregados ASC, c.num_licencia ASC;


-- 8.
-- Pregunta: ¿Qué empresas asociadas aún no han registrado ningún paquete en la plataforma?
-- Resultado: 1 fila (Empresa 9 - NIT 900000009-9).
-- Qué veo: De las 9 empresas afiliadas, solo la Empresa 9 no tiene ningún paquete asociado en la base de datos.
-- Qué significa: Es un cliente corporativo ya creado y activo contractualmente que todavía no ha iniciado operación logística con nosotros.
-- Qué decido: Asignar un ejecutivo comercial para contactar a Empresa 9 esta semana y agendar su primer envío piloto.
SELECT emp.nit,
       emp.razon_social
FROM empresa emp
WHERE NOT EXISTS (
  SELECT 1
  FROM paquete p
  WHERE p.empresa = emp.nit
);


-- 9.
-- Pregunta: ¿Qué envíos tuvieron un costo superior al promedio de los envíos de su misma ruta?
-- Resultado: 15 filas (desde el envío 32 en RUTA-01 hasta el envío 9 en RUTA-11).
-- Qué veo: 15 de los 38 envíos superaron el costo promedio de su propia ruta (destacando RUTA-02 con envíos de $25.000 y $18.000).
-- Qué significa: Dentro de una misma ruta existen variaciones importantes de tarifa.
-- Qué decido: Analizar los envíos que superan el promedio para identificar posibles oportunidades de optimización de costos.
SELECT e.id AS id_envio,
       e.id_ruta,
       e.costo
FROM envio e
WHERE e.costo > (
  SELECT AVG(e2.costo)
  FROM envio e2
  WHERE e2.id_ruta = e.id_ruta
)
ORDER BY e.id_ruta ASC, e.costo DESC;


-- 10.
-- Pregunta: ¿Qué paquetes pueden ser transportados por al menos uno de los vehículos disponibles según su capacidad de carga?
-- Resultado: 41 filas idénticas en ambas versiones (todos los paquetes pesan entre 0.50 kg y 14.25 kg, dentro de los 200 kg del vehículo disponible ABC005).
-- Qué veo: Los 41 paquetes registrados cumplen la restricción de peso para ser transportados por al menos un vehículo disponible en flota.
-- Qué significa: Ningún paquete queda bloqueado por sobrepeso frente a la capacidad actual disponible.
-- Qué decido: Asignar los paquetes a vehículos con suficiente capacidad de carga, evitando sobrecargas y aprovechando los recursos disponibles.

-- Versión con ANY:
SELECT p.id, p.descripcion, p.peso
FROM paquete p
WHERE p.peso <= ANY (
  SELECT tv.capacidad_vehiculo
  FROM vehiculo v
  INNER JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
  WHERE v.estado = 'Disponible'
);

-- Versión equivalente con MAX:
SELECT p.id, p.descripcion, p.peso
FROM paquete p
WHERE p.peso <= (
  SELECT MAX(tv.capacidad_vehiculo)
  FROM vehiculo v
  INNER JOIN tipo_vehiculo tv ON tv.tipo = v.tipo_vehiculo
  WHERE v.estado = 'Disponible'
);