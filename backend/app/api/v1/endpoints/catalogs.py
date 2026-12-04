from fastapi import APIRouter
from app.repositories.catalog import CatalogRepository
from app.utils.errors import handle_pg_error

router = APIRouter(prefix="/catalogs", tags=["Catalogs"])


@router.get("/pets")
def list_pets_catalog():
    try:
        return CatalogRepository.get_active_pets()
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/veterinarians")
def list_veterinarians_catalog():
    try:
        return CatalogRepository.get_active_veterinarians()
    except Exception as exc:
        raise handle_pg_error(exc)