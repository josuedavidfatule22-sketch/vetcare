-- =====================================================================
-- VetCare - Equipo 2
-- Consultas de Reportes Analíticos (solo lectura)
-- Alineadas 100 % con backend/app/repositories/report.py
-- Técnicas: JOIN (3+ tablas), LEFT JOIN, agregación + GROUP BY,
--           GROUP BY + HAVING (sin subconsultas) y 1 reporte extra con subconsulta.
-- =====================================================================


-- ---------------------------------------------------------------------
-- REPORTE 1 - JOIN de 3+ tablas
-- Pregunta: ¿Cuál es el detalle de las 30 citas más recientes, incluyendo
-- mascota, especie, propietario, veterinario asignado y su especialidad?
-- ---------------------------------------------------------------------
SELECT
    T1.id AS appointment_id,
    T1.scheduled_at,
    T1.status,
    T2.name AS pet_name,
    T5.name AS species_name,
    T3.first_name || ' ' || T3.last_name AS owner_name,
    T6.first_name || ' ' || T6.last_name AS veterinarian_name,
    T7.name AS specialty_name,
    T1.reason
FROM 
    vetcare.appointments T1
JOIN 
    vetcare.pets T2 ON T2.id = T1.pet_id
JOIN 
    vetcare.clients T3 ON T3.id = T2.client_id
JOIN 
    vetcare.breeds T4 ON T4.id = T2.breed_id
JOIN 
    vetcare.species T5 ON T5.id = T4.species_id
JOIN 
    vetcare.veterinarians T6 ON T6.id = T1.veterinarian_id
JOIN 
    vetcare.specialties T7 ON T7.id = T6.specialty_id
ORDER BY T1.scheduled_at DESC
LIMIT 30;


-- ---------------------------------------------------------------------
-- REPORTE 2 - LEFT JOIN
-- Pregunta: ¿Qué mascotas registradas nunca han tenido una cita en la
-- clínica y cómo contactar a sus propietarios?
-- ---------------------------------------------------------------------
SELECT
    T1.id AS pet_id,
    T1.name AS pet_name,
    T4.name AS species_name,
    T2.first_name || ' ' || T2.last_name AS owner_name,
    T2.phone AS owner_phone
FROM 
    vetcare.pets T1
JOIN 
    vetcare.clients T2 ON T2.id = T1.client_id
JOIN 
    vetcare.breeds T3 ON T3.id = T1.breed_id
JOIN 
    vetcare.species T4 ON T4.id = T3.species_id
LEFT JOIN 
    vetcare.appointments T5 ON T5.pet_id = T1.id
WHERE T5.id IS NULL
ORDER BY T1.name;


-- ---------------------------------------------------------------------
-- REPORTE 3 - Funciones agregadas + GROUP BY
-- Pregunta: ¿Cuántas citas ha atendido cada veterinario (por estado)
-- y cuánto ha facturado en servicios de citas completadas?
-- ---------------------------------------------------------------------
SELECT
    T1.id AS veterinarian_id,
    T1.first_name || ' ' || T1.last_name AS veterinarian_name,
    T2.name AS specialty_name,
    COUNT(DISTINCT T3.id) AS total_appointments,
    COUNT(DISTINCT T3.id) FILTER (WHERE T3.status = 'Completada') AS completed_count,
    COUNT(DISTINCT T3.id) FILTER (WHERE T3.status = 'Programada') AS scheduled_count,
    COUNT(DISTINCT T3.id) FILTER (WHERE T3.status = 'Cancelada') AS cancelled_count,
    COALESCE(SUM(T4.quantity * T4.unit_price), 0) AS total_billed
FROM 
    vetcare.veterinarians T1
JOIN 
    vetcare.specialties T2 ON T2.id = T1.specialty_id
LEFT JOIN 
    vetcare.appointments T3 ON T3.veterinarian_id = T1.id
LEFT JOIN 
    vetcare.appointment_services T4
    ON T4.appointment_id = T3.id
    AND T3.status = 'Completada'
GROUP BY 
    T1.id, T1.first_name, T1.last_name, T2.name
ORDER BY 
    total_billed DESC, total_appointments DESC;


-- ---------------------------------------------------------------------
-- REPORTE 4 - GROUP BY + HAVING (sin subconsultas)
-- Pregunta: ¿Qué clientes han tenido más de 3 citas completadas con
-- sus mascotas?
-- ---------------------------------------------------------------------
SELECT
    T1.id AS client_id,
    T1.first_name || ' ' || T1.last_name AS client_name,
    T1.phone,
    T1.email,
    COUNT(T3.id) AS completed_appointments
FROM 
    vetcare.clients T1
JOIN 
    vetcare.pets T2 ON T2.client_id = T1.id
JOIN 
    vetcare.appointments T3 ON T3.pet_id = T2.id
WHERE 
    T3.status = 'Completada'
GROUP BY 
    T1.id, T1.first_name, T1.last_name, T1.phone, T1.email
HAVING 
    COUNT(T3.id) > 3
ORDER BY completed_appointments DESC, client_name ASC;


-- ---------------------------------------------------------------------
-- REPORTE 5 (Extra) - Subconsulta escalar
-- Pregunta: ¿Qué citas superaron el valor promedio facturado por cita
-- en la clínica?
-- ---------------------------------------------------------------------
SELECT
    T1.id AS appointment_id,
    T1.scheduled_at,
    T2.name AS pet_name,
    T3.first_name || ' ' || T3.last_name AS veterinarian_name,
    SUM(T4.quantity * T4.unit_price) AS total_billed
FROM 
    vetcare.appointments T1
JOIN 
    vetcare.pets T2 ON T2.id = T1.pet_id
JOIN
    vetcare.veterinarians T3 ON T3.id = T1.veterinarian_id
JOIN 
    vetcare.appointment_services T4 ON T4.appointment_id = T1.id
GROUP BY 
    T1.id, T1.scheduled_at, T2.name, T3.first_name, T3.last_name
HAVING SUM(T4.quantity * T4.unit_price) > (
    SELECT AVG(T6.appt_total)
    FROM (
        SELECT SUM(T5.quantity * T5.unit_price) AS appt_total
        FROM 
            vetcare.appointment_services T5
        GROUP BY T5.appointment_id
    ) T6
)
ORDER BY total_billed DESC;