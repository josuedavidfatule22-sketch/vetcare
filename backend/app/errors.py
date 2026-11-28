from fastapi import HTTPException
from psycopg import errors as pg_errors


def handle_pg_error(exc: Exception) -> HTTPException:
    if isinstance(exc, pg_errors.ForeignKeyViolation):
        return HTTPException(
            status_code=409,
            detail="Conflicto de integridad referencial: el registro relacionado no existe o está en uso.",
        )
    if isinstance(exc, pg_errors.UniqueViolation):
        return HTTPException(
            status_code=409,
            detail="Ya existe un registro con esos datos únicos.",
        )
    if isinstance(exc, pg_errors.CheckViolation):
        return HTTPException(
            status_code=400,
            detail="Uno de los valores incumple las reglas de validación de la base de datos.",
        )
    if isinstance(exc, pg_errors.NotNullViolation):
        return HTTPException(
            status_code=400,
            detail="Falta un campo obligatorio requerido por la base de datos.",
        )
    return HTTPException(
        status_code=500,
        detail="Error interno al ejecutar la operación en la base de datos.",
    )