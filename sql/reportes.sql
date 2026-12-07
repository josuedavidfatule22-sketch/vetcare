-- =====================================================================
-- VetCare - Equipo 2
-- Reportes operativos (solo lectura), todos construidos sobre
-- vetcare.appointments.
-- Tecnicas: JOIN, LEFT JOIN, funciones de agregacion y HAVING.
-- Estos reportes no llevan parametros: se pueden ejecutar tal cual.
-- =====================================================================


-- ---------------------------------------------------------------------
-- REPORTE 1 - JOIN + COUNT + SUM
-- Pregunta: cuanto han generado por servicios las citas completadas de
-- cada veterinario, segun su especialidad?
-- ---------------------------------------------------------------------
SELECT
    V.first_name || ' ' || V.last_name AS veterinario,
    SP.name                            AS especialidad,
    COUNT(DISTINCT A.id)               AS citas_completadas,
    SUM(S.quantity * S.unit_price)     AS ingresos_servicios
FROM vetcare.appointments A
JOIN vetcare.veterinarians V         ON V.id  = A.veterinarian_id
JOIN vetcare.specialties SP          ON SP.id = V.specialty_id
JOIN vetcare.appointment_services S  ON S.appointment_id = A.id
WHERE A.status = 'Completada'
GROUP BY V.id, V.first_name, V.last_name, SP.name
ORDER BY ingresos_servicios DESC;


-- ---------------------------------------------------------------------
-- REPORTE 2 - LEFT JOIN + COUNT
-- Pregunta: cuantas citas ha tenido cada especie, incluidas las especies
-- que todavia no tienen ninguna?
-- Nota: con LEFT JOIN la especie sin mascotas o sin citas sigue
-- apareciendo con 0; con JOIN normal desapareceria del resultado.
-- ---------------------------------------------------------------------
SELECT
    SPC.name        AS especie,
    COUNT(A.id)     AS total_citas,
    COUNT(A.id) FILTER (WHERE A.status = 'Programada') AS programadas,
    COUNT(A.id) FILTER (WHERE A.status = 'Completada') AS completadas,
    COUNT(A.id) FILTER (WHERE A.status = 'Cancelada')  AS canceladas
FROM vetcare.species SPC
LEFT JOIN vetcare.breeds B        ON B.species_id = SPC.id
LEFT JOIN vetcare.pets P          ON P.breed_id   = B.id
LEFT JOIN vetcare.appointments A  ON A.pet_id     = P.id
GROUP BY SPC.id, SPC.name
ORDER BY total_citas DESC, especie;


-- ---------------------------------------------------------------------
-- REPORTE 3 - JOIN + funciones de agregacion (COUNT, SUM, AVG, MAX)
-- Pregunta: que servicios se prestan mas en las citas completadas y
-- cuanto ingreso genera cada uno?
-- ---------------------------------------------------------------------
SELECT
    SV.name                          AS servicio,
    COUNT(S.id)                      AS citas_con_el_servicio,
    SUM(S.quantity)                  AS unidades_prestadas,
    SUM(S.quantity * S.unit_price)   AS ingreso_total,
    ROUND(AVG(S.unit_price), 2)      AS precio_promedio,
    MAX(S.unit_price)                AS precio_maximo
FROM vetcare.appointment_services S
JOIN vetcare.services SV      ON SV.id = S.service_id
JOIN vetcare.appointments A   ON A.id  = S.appointment_id
WHERE A.status = 'Completada'
GROUP BY SV.id, SV.name
ORDER BY ingreso_total DESC;


-- ---------------------------------------------------------------------
-- REPORTE 4 - JOIN + agregacion + HAVING
-- Pregunta: que propietarios han tenido 2 o mas citas, y con cuantas
-- mascotas?
-- Nota: HAVING filtra grupos ya agregados (el total de citas por
-- propietario); el WHERE no puede hacerlo porque se evalua antes de
-- agrupar. Si sale vacio, baja el umbral a >= 1 para probar.
-- ---------------------------------------------------------------------
SELECT
    C.first_name || ' ' || C.last_name AS propietario,
    COUNT(DISTINCT P.id)               AS mascotas_con_citas,
    COUNT(A.id)                        AS total_citas,
    MIN(A.scheduled_at)                AS primera_cita,
    MAX(A.scheduled_at)                AS ultima_cita
FROM vetcare.appointments A
JOIN vetcare.pets P     ON P.id = A.pet_id
JOIN vetcare.clients C  ON C.id = P.client_id
GROUP BY C.id, C.first_name, C.last_name
HAVING COUNT(A.id) >= 2
ORDER BY total_citas DESC, propietario;
