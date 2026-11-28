from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status
from app.db import get_conn
from app.errors import handle_pg_error
from app.schemas import AppointmentCreate, AppointmentStatusPatch, AppointmentUpdate

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


@router.get("")
def list_appointments(
    q: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
):
    sql = """
        SELECT
            a.id,
            a.pet_id,
            p.name AS pet_name,
            c.first_name || ' ' || c.last_name AS owner_name,
            a.veterinarian_id,
            v.first_name || ' ' || v.last_name AS veterinarian_name,
            a.scheduled_at,
            a.reason,
            a.status,
            a.notes,
            a.created_at
        FROM vetcare.appointments a
        JOIN vetcare.pets p ON p.id = a.pet_id
        JOIN vetcare.clients c ON c.id = p.client_id
        JOIN vetcare.veterinarians v ON v.id = a.veterinarian_id
        WHERE (%s::TEXT IS NULL OR a.status = %s)
          AND (
              %s::TEXT IS NULL
              OR p.name ILIKE '%%' || %s || '%%'
              OR (c.first_name || ' ' || c.last_name) ILIKE '%%' || %s || '%%'
              OR (v.first_name || ' ' || v.last_name) ILIKE '%%' || %s || '%%'
              OR a.reason ILIKE '%%' || %s || '%%'
          )
        ORDER BY a.scheduled_at DESC, a.id DESC;
    """
    search_term = q.strip() if q and q.strip() else None
    status_val = status_filter.strip() if status_filter and status_filter.strip() else None
    params = (status_val, status_val, search_term, search_term, search_term, search_term, search_term)

    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/{appointment_id}")
def get_appointment(appointment_id: int):
    sql = """
        SELECT
            a.id,
            a.pet_id,
            p.name AS pet_name,
            c.first_name || ' ' || c.last_name AS owner_name,
            a.veterinarian_id,
            v.first_name || ' ' || v.last_name AS veterinarian_name,
            a.scheduled_at,
            a.reason,
            a.status,
            a.notes,
            a.created_at
        FROM vetcare.appointments a
        JOIN vetcare.pets p ON p.id = a.pet_id
        JOIN vetcare.clients c ON c.id = p.client_id
        JOIN vetcare.veterinarians v ON v.id = a.veterinarian_id
        WHERE a.id = %s;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (appointment_id,))
                row = cur.fetchone()
    except Exception as exc:
        raise handle_pg_error(exc)

    if not row:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")
    return row


@router.post("", status_code=status.HTTP_201_CREATED)
def create_appointment(payload: AppointmentCreate):
    sql = """
        INSERT INTO vetcare.appointments (pet_id, veterinarian_id, scheduled_at, reason, notes)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id, pet_id, veterinarian_id, scheduled_at, reason, status, notes, created_at;
    """
    params = (
        payload.pet_id,
        payload.veterinarian_id,
        payload.scheduled_at,
        payload.reason.strip(),
        payload.notes.strip() if payload.notes else None,
    )
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()
            conn.commit()
            return row
    except Exception as exc:
        raise handle_pg_error(exc)


@router.put("/{appointment_id}")
def update_appointment(appointment_id: int, payload: AppointmentUpdate):
    sql = """
        UPDATE vetcare.appointments
        SET pet_id = %s,
            veterinarian_id = %s,
            scheduled_at = %s,
            reason = %s,
            notes = %s
        WHERE id = %s
        RETURNING id, pet_id, veterinarian_id, scheduled_at, reason, status, notes, created_at;
    """
    params = (
        payload.pet_id,
        payload.veterinarian_id,
        payload.scheduled_at,
        payload.reason.strip(),
        payload.notes.strip() if payload.notes else None,
        appointment_id,
    )
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()
            conn.commit()
    except Exception as exc:
        raise handle_pg_error(exc)

    if not row:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")
    return row


@router.patch("/{appointment_id}/status")
def patch_appointment_status(appointment_id: int, payload: AppointmentStatusPatch):
    sql = """
        UPDATE vetcare.appointments
        SET status = %s,
            notes = COALESCE(%s, notes)
        WHERE id = %s AND status = 'Programada'
        RETURNING id, status, notes;
    """
    params = (
        payload.status,
        payload.notes.strip() if payload.notes else None,
        appointment_id,
    )
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()
            conn.commit()
    except Exception as exc:
        raise handle_pg_error(exc)

    if not row:
        raise HTTPException(
            status_code=409,
            detail="La cita no existe o ya no está en estado 'Programada'.",
        )
    return row


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: int):
    sql = """
        DELETE FROM vetcare.appointments
        WHERE id = %s
        RETURNING id;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (appointment_id,))
                row = cur.fetchone()
            conn.commit()
    except Exception as exc:
        raise handle_pg_error(exc)

    if not row:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")