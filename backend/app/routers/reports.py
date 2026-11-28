from fastapi import APIRouter
from app.db import get_conn
from app.errors import handle_pg_error

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/appointments-detail")
def report_appointments_detail():
    sql = """
        SELECT
            a.id AS appointment_id,
            a.scheduled_at,
            a.status,
            p.name AS pet_name,
            s.name AS species_name,
            c.first_name || ' ' || c.last_name AS owner_name,
            v.first_name || ' ' || v.last_name AS veterinarian_name,
            sp.name AS specialty_name,
            a.reason
        FROM vetcare.appointments a
        JOIN vetcare.pets p ON p.id = a.pet_id
        JOIN vetcare.clients c ON c.id = p.client_id
        JOIN vetcare.breeds b ON b.id = p.breed_id
        JOIN vetcare.species s ON s.id = b.species_id
        JOIN vetcare.veterinarians v ON v.id = a.veterinarian_id
        JOIN vetcare.specialties sp ON sp.id = v.specialty_id
        ORDER BY a.scheduled_at DESC
        LIMIT 30;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/pets-without-appointments")
def report_pets_without_appointments():
    sql = """
        SELECT
            p.id AS pet_id,
            p.name AS pet_name,
            s.name AS species_name,
            c.first_name || ' ' || c.last_name AS owner_name,
            c.phone AS owner_phone
        FROM vetcare.pets p
        JOIN vetcare.clients c ON c.id = p.client_id
        JOIN vetcare.breeds b ON b.id = p.breed_id
        JOIN vetcare.species s ON s.id = b.species_id
        LEFT JOIN vetcare.appointments a ON a.pet_id = p.id
        WHERE a.id IS NULL
        ORDER BY p.name;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/appointments-by-veterinarian")
def report_appointments_by_veterinarian():
    sql = """
        SELECT
            v.id AS veterinarian_id,
            v.first_name || ' ' || v.last_name AS veterinarian_name,
            sp.name AS specialty_name,
            COUNT(a.id) AS total_appointments,
            COUNT(a.id) FILTER (WHERE a.status = 'Completada') AS completed_count,
            COUNT(a.id) FILTER (WHERE a.status = 'Programada') AS scheduled_count,
            COUNT(a.id) FILTER (WHERE a.status = 'Cancelada') AS cancelled_count
        FROM vetcare.veterinarians v
        JOIN vetcare.specialties sp ON sp.id = v.specialty_id
        LEFT JOIN vetcare.appointments a ON a.veterinarian_id = v.id
        GROUP BY v.id, v.first_name, v.last_name, sp.name
        ORDER BY total_appointments DESC;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/frequent-pets")
def report_frequent_pets():
    sql = """
        SELECT
            p.id AS pet_id,
            p.name AS pet_name,
            c.first_name || ' ' || c.last_name AS owner_name,
            COUNT(a.id) AS total_appointments
        FROM vetcare.pets p
        JOIN vetcare.clients c ON c.id = p.client_id
        JOIN vetcare.appointments a ON a.pet_id = p.id
        GROUP BY p.id, p.name, c.first_name, c.last_name
        HAVING COUNT(a.id) >= 4
        ORDER BY total_appointments DESC, p.name;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/high-value-appointments")
def report_high_value_appointments():
    sql = """
        SELECT
            a.id AS appointment_id,
            a.scheduled_at,
            p.name AS pet_name,
            v.first_name || ' ' || v.last_name AS veterinarian_name,
            SUM(aps.quantity * aps.unit_price) AS total_billed
        FROM vetcare.appointments a
        JOIN vetcare.pets p ON p.id = a.pet_id
        JOIN vetcare.veterinarians v ON v.id = a.veterinarian_id
        JOIN vetcare.appointment_services aps ON aps.appointment_id = a.id
        GROUP BY a.id, a.scheduled_at, p.name, v.first_name, v.last_name
        HAVING SUM(aps.quantity * aps.unit_price) > (
            SELECT AVG(appt_total)
            FROM (
                SELECT SUM(quantity * unit_price) AS appt_total
                FROM vetcare.appointment_services
                GROUP BY appointment_id
            ) AS totals
        )
        ORDER BY total_billed DESC;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)