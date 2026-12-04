from app.core.database import db


class CatalogRepository:
    @staticmethod
    def get_active_pets() -> list[dict]:
        sql = """
            SELECT
                T1.id,
                T1.name || ' (' || T2.first_name || ' ' || T2.last_name || ')' AS label
            FROM vetcare.pets T1
            JOIN vetcare.clients T2 ON T2.id = T1.client_id
            WHERE T1.is_active = TRUE
            ORDER BY T1.name ASC;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()

    @staticmethod
    def get_active_veterinarians() -> list[dict]:
        sql = """
            SELECT
                T1.id,
                'Dr(a). ' || T1.first_name || ' ' || T1.last_name || ' - ' || T2.name AS label
            FROM vetcare.veterinarians T1
            JOIN vetcare.specialties T2 ON T2.id = T1.specialty_id
            WHERE T1.is_active = TRUE
            ORDER BY T1.first_name ASC, T1.last_name ASC;
        """
        with db.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()