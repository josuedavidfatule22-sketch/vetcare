-- =====================================================================
-- VetCare - Equipo 2
-- CRUD de la tabla vetcare.appointments
-- SQL escrito a mano y parametrizado (sin ORM).
-- Los marcadores %s son los de psycopg: el valor nunca se concatena
-- al texto de la consulta. Para probar en el SQL Editor de Neon,
-- reemplaza cada %s por un valor literal.
-- =====================================================================


-- ---------------------------------------------------------------------
-- 1. LISTAR (READ) con JOIN a mascota, propietario y veterinario.
--    Parametros: estado (x2), texto de busqueda (x5).
--    Si un parametro es NULL, ese filtro no se aplica.
-- ---------------------------------------------------------------------
SELECT
    T1.id,
    T1.pet_id,
    T2.name AS pet_name,
    T3.first_name || ' ' || T3.last_name AS owner_name,
    T1.veterinarian_id,
    T4.first_name || ' ' || T4.last_name AS veterinarian_name,
    T1.scheduled_at,
    T1.reason,
    T1.status,
    T1.notes,
    T1.created_at
FROM vetcare.appointments T1
JOIN vetcare.pets T2 ON T2.id = T1.pet_id
JOIN vetcare.clients T3 ON T3.id = T2.client_id
JOIN vetcare.veterinarians T4 ON T4.id = T1.veterinarian_id
WHERE (%s::TEXT IS NULL OR T1.status = %s)
  AND (
      %s::TEXT IS NULL
      OR T2.name ILIKE '%%' || %s || '%%'
      OR (T3.first_name || ' ' || T3.last_name) ILIKE '%%' || %s || '%%'
      OR (T4.first_name || ' ' || T4.last_name) ILIKE '%%' || %s || '%%'
      OR T1.reason ILIKE '%%' || %s || '%%'
  )
ORDER BY T1.scheduled_at DESC, T1.id DESC;


-- ---------------------------------------------------------------------
-- 2. OBTENER POR ID (READ). Parametro: id de la cita.
-- ---------------------------------------------------------------------
SELECT
    T1.id,
    T1.pet_id,
    T2.name AS pet_name,
    T3.first_name || ' ' || T3.last_name AS owner_name,
    T1.veterinarian_id,
    T4.first_name || ' ' || T4.last_name AS veterinarian_name,
    T1.scheduled_at,
    T1.reason,
    T1.status,
    T1.notes,
    T1.created_at
FROM vetcare.appointments T1
JOIN vetcare.pets T2 ON T2.id = T1.pet_id
JOIN vetcare.clients T3 ON T3.id = T2.client_id
JOIN vetcare.veterinarians T4 ON T4.id = T1.veterinarian_id
WHERE T1.id = %s;


-- ---------------------------------------------------------------------
-- 3. CREAR (CREATE).
--    Parametros: pet_id, veterinarian_id, scheduled_at, reason, notes.
--    El estado inicial lo asigna el valor por defecto de la tabla.
-- ---------------------------------------------------------------------
INSERT INTO vetcare.appointments (pet_id, veterinarian_id, scheduled_at, reason, notes)
VALUES (%s, %s, %s, %s, %s)
RETURNING id, pet_id, veterinarian_id, scheduled_at, reason, status, notes, created_at;


-- ---------------------------------------------------------------------
-- 4. ACTUALIZAR (UPDATE).
--    Parametros: pet_id, veterinarian_id, scheduled_at, reason, notes, id.
-- ---------------------------------------------------------------------
UPDATE vetcare.appointments T1
SET pet_id = %s,
    veterinarian_id = %s,
    scheduled_at = %s,
    reason = %s,
    notes = %s
WHERE T1.id = %s
RETURNING T1.id, T1.pet_id, T1.veterinarian_id, T1.scheduled_at, T1.reason, T1.status, T1.notes, T1.created_at;


-- ---------------------------------------------------------------------
-- 5. ELIMINAR (DELETE). Parametro: id de la cita.
-- ---------------------------------------------------------------------
DELETE FROM vetcare.appointments T1
WHERE T1.id = %s
RETURNING T1.id;


-- =====================================================================
-- RETO PARTICULAR: transicion controlada de estado
-- PATCH /api/appointments/{id}/status
-- Regla de negocio: solo una cita 'Programada' puede pasar a
-- 'Completada' o 'Cancelada'. Si no cumple, el UPDATE no afecta filas.
-- Parametros: nuevo estado, id.
-- =====================================================================
UPDATE vetcare.appointments T1
SET status = %s
WHERE T1.id = %s AND T1.status = 'Programada'
RETURNING T1.id, T1.status, T1.notes;

-- Consulta auxiliar: cuando el UPDATE anterior no devuelve fila, el
-- backend consulta el estado actual para distinguir "la cita no existe"
-- de "la cita ya no esta Programada" y responder con un mensaje claro.
SELECT T1.status
FROM vetcare.appointments T1
WHERE T1.id = %s;
