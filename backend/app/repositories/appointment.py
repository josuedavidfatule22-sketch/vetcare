from datetime import datetime
from typing import Optional
from app.core.database import db


class AppointmentRepository:
    @staticmethod
    def get_all(q: Optional[str] = None, status: Optional[str] = None) -> list[dict]:
        sql = """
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
        """
        status_term = status.strip() if status and status.strip() else None
        search_term = q.strip() if q and q.strip() else None
        params = (
            status_term,
            status_term,
            search_term,
            search_term,
            search_term,
            search_term,
            search_term,
        )

        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchall()

    @staticmethod
    def get_by_id(appointment_id: int) -> Optional[dict]:
        sql = """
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
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (appointment_id,))
                return cur.fetchone()

    @staticmethod
    def create(
        pet_id: int,
        veterinarian_id: int,
        scheduled_at: datetime,
        reason: str,
        notes: Optional[str],
    ) -> dict:
        sql = """
            INSERT INTO vetcare.appointments (pet_id, veterinarian_id, scheduled_at, reason, notes)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id, pet_id, veterinarian_id, scheduled_at, reason, status, notes, created_at;
        """
        params = (
            pet_id,
            veterinarian_id,
            scheduled_at,
            reason.strip(),
            notes.strip() if notes else None,
        )
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()
            conn.commit()
            return row

    @staticmethod
    def update(
        appointment_id: int,
        pet_id: int,
        veterinarian_id: int,
        scheduled_at: datetime,
        reason: str,
        notes: Optional[str],
    ) -> Optional[dict]:
        sql = """
            UPDATE vetcare.appointments T1
            SET pet_id = %s,
                veterinarian_id = %s,
                scheduled_at = %s,
                reason = %s,
                notes = %s
            WHERE T1.id = %s
            RETURNING T1.id, T1.pet_id, T1.veterinarian_id, T1.scheduled_at, T1.reason, T1.status, T1.notes, T1.created_at;
        """
        params = (
            pet_id,
            veterinarian_id,
            scheduled_at,
            reason.strip(),
            notes.strip() if notes else None,
            appointment_id,
        )
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                row = cur.fetchone()
            conn.commit()
            return row

    @staticmethod
    def update_status(appointment_id: int, new_status: str) -> Optional[dict]:
        sql = """
            UPDATE vetcare.appointments T1
            SET status = %s
            WHERE T1.id = %s AND T1.status = 'Programada'
            RETURNING T1.id, T1.status, T1.notes;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (new_status, appointment_id))
                row = cur.fetchone()
            conn.commit()
            return row

    @staticmethod
    def get_status(appointment_id: int) -> Optional[str]:
        sql = "SELECT T1.status FROM vetcare.appointments T1 WHERE T1.id = %s;"
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (appointment_id,))
                row = cur.fetchone()
                return row["status"] if row else None

    @staticmethod
    def delete(appointment_id: int) -> Optional[dict]:
        sql = """
            DELETE FROM vetcare.appointments T1
            WHERE T1.id = %s
            RETURNING T1.id;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, (appointment_id,))
                row = cur.fetchone()
            conn.commit()
            return row