from fastapi import APIRouter
from app.db import get_conn
from app.errors import handle_pg_error

router = APIRouter(prefix="/api/catalogs", tags=["Catalogs"])


@router.get("/pets")
def list_active_pets():
    sql = """
        SELECT
            p.id,
            p.name AS pet_name,
            s.name AS species_name,
            b.name AS breed_name,
            c.first_name || ' ' || c.last_name AS owner_name
        FROM vetcare.pets p
        JOIN vetcare.clients c ON c.id = p.client_id
        JOIN vetcare.breeds b ON b.id = p.breed_id
        JOIN vetcare.species s ON s.id = b.species_id
        WHERE p.is_active = TRUE
        ORDER BY p.name, c.last_name;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/veterinarians")
def list_active_veterinarians():
    sql = """
        SELECT
            v.id,
            v.first_name || ' ' || v.last_name AS full_name,
            sp.name AS specialty_name,
            v.professional_card
        FROM vetcare.veterinarians v
        JOIN vetcare.specialties sp ON sp.id = v.specialty_id
        WHERE v.is_active = TRUE
        ORDER BY v.first_name, v.last_name;
    """
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
    except Exception as exc:
        raise handle_pg_error(exc)