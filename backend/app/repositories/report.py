from app.core.database import db


class ReportRepository:
    @staticmethod
    def get_appointments_detail() -> list[dict]:
        """Reporte 1: JOIN de 3+ tablas (30 citas más recientes con mascota, especie, dueño, veterinario y especialidad)."""
        sql = """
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
            FROM vetcare.appointments T1
            JOIN vetcare.pets T2 ON T2.id = T1.pet_id
            JOIN vetcare.clients T3 ON T3.id = T2.client_id
            JOIN vetcare.breeds T4 ON T4.id = T2.breed_id
            JOIN vetcare.species T5 ON T5.id = T4.species_id
            JOIN vetcare.veterinarians T6 ON T6.id = T1.veterinarian_id
            JOIN vetcare.specialties T7 ON T7.id = T6.specialty_id
            ORDER BY T1.scheduled_at DESC
            LIMIT 30;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def get_pets_without_appointments() -> list[dict]:
        """Reporte 2: LEFT JOIN (mascotas registradas que nunca han tenido una cita)."""
        sql = """
            SELECT
                T1.id AS pet_id,
                T1.name AS pet_name,
                T4.name AS species_name,
                T2.first_name || ' ' || T2.last_name AS owner_name,
                T2.phone AS owner_phone
            FROM vetcare.pets T1
            JOIN vetcare.clients T2 ON T2.id = T1.client_id
            JOIN vetcare.breeds T3 ON T3.id = T1.breed_id
            JOIN vetcare.species T4 ON T4.id = T3.species_id
            LEFT JOIN vetcare.appointments T5 ON T5.pet_id = T1.id
            WHERE T5.id IS NULL
            ORDER BY T1.name;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def get_appointments_by_veterinarian() -> list[dict]:
        """Reporte 3: Función agregada + GROUP BY (citas totales y por estado de cada veterinario)."""
        sql = """
            SELECT
                T1.id AS veterinarian_id,
                T1.first_name || ' ' || T1.last_name AS veterinarian_name,
                T2.name AS specialty_name,
                COUNT(T3.id) AS total_appointments,
                COUNT(T3.id) FILTER (WHERE T3.status = 'Completada') AS completed_count,
                COUNT(T3.id) FILTER (WHERE T3.status = 'Programada') AS scheduled_count,
                COUNT(T3.id) FILTER (WHERE T3.status = 'Cancelada') AS cancelled_count
            FROM vetcare.veterinarians T1
            JOIN vetcare.specialties T2 ON T2.id = T1.specialty_id
            LEFT JOIN vetcare.appointments T3 ON T3.veterinarian_id = T1.id
            GROUP BY T1.id, T1.first_name, T1.last_name, T2.name
            ORDER BY total_appointments DESC;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def get_frequent_pets() -> list[dict]:
        """Reporte 4: GROUP BY + HAVING sin subconsultas (mascotas con 4 o más citas)."""
        sql = """
            SELECT
                T1.id AS pet_id,
                T1.name AS pet_name,
                T2.first_name || ' ' || T2.last_name AS owner_name,
                COUNT(T3.id) AS total_appointments
            FROM vetcare.pets T1
            JOIN vetcare.clients T2 ON T2.id = T1.client_id
            JOIN vetcare.appointments T3 ON T3.pet_id = T1.id
            GROUP BY T1.id, T1.name, T2.first_name, T2.last_name
            HAVING COUNT(T3.id) >= 4
            ORDER BY total_appointments DESC, T1.name;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def get_high_value_appointments() -> list[dict]:
        """Reporte 5 (extra): Subconsulta escalar (citas que superaron el valor promedio facturado)."""
        sql = """
            SELECT
                T1.id AS appointment_id,
                T1.scheduled_at,
                T2.name AS pet_name,
                T3.first_name || ' ' || T3.last_name AS veterinarian_name,
                SUM(T4.quantity * T4.unit_price) AS total_billed
            FROM vetcare.appointments T1
            JOIN vetcare.pets T2 ON T2.id = T1.pet_id
            JOIN vetcare.veterinarians T3 ON T3.id = T1.veterinarian_id
            JOIN vetcare.appointment_services T4 ON T4.appointment_id = T1.id
            GROUP BY T1.id, T1.scheduled_at, T2.name, T3.first_name, T3.last_name
            HAVING SUM(T4.quantity * T4.unit_price) > (
                SELECT AVG(T6.appt_total)
                FROM (
                    SELECT SUM(T5.quantity * T5.unit_price) AS appt_total
                    FROM vetcare.appointment_services T5
                    GROUP BY T5.appointment_id
                ) T6
            )
            ORDER BY total_billed DESC;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()