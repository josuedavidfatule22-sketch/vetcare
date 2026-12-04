from fastapi import HTTPException
from psycopg import InterfaceError, OperationalError, errors as pg_errors

REQUIRED_FIELD_LABELS = {
    "pet_id": "mascota (pet_id)",
    "veterinarian_id": "veterinario (veterinarian_id)",
    "scheduled_at": "fecha y hora (scheduled_at)",
    "reason": "motivo de la consulta (reason)",
    "status": "estado de la cita (status)",
}


def handle_pg_error(exc: Exception) -> HTTPException:
    if isinstance(exc, HTTPException):
        return exc

    diag = getattr(exc, "diag", None)
    constraint = (getattr(diag, "constraint_name", None) or "").lower()
    table = (getattr(diag, "table_name", None) or "").lower()
    column = (getattr(diag, "column_name", None) or "").lower()
    detail = (getattr(diag, "message_detail", None) or "").lower()

    if isinstance(exc, pg_errors.ForeignKeyViolation):
        if (
            "appointment_services" in table
            or "appointment_services" in constraint
            or "still referenced" in detail
            or "todavía es referida" in detail
        ):
            return HTTPException(
                status_code=409,
                detail="No se puede eliminar la cita porque ya tiene servicios facturados.",
            )
        if "pet_id" in constraint or "pet_id" in detail:
            return HTTPException(
                status_code=409,
                detail="La mascota seleccionada (pet_id) no existe en la base de datos.",
            )
        if "veterinarian_id" in constraint or "veterinarian_id" in detail:
            return HTTPException(
                status_code=409,
                detail="El veterinario seleccionado (veterinarian_id) no existe en la base de datos.",
            )
        return HTTPException(
            status_code=409,
            detail="Conflicto de integridad referencial: el registro relacionado no existe o tiene registros asociados.",
        )

    if isinstance(exc, pg_errors.CheckViolation):
        if "status" in constraint or "status" in detail:
            return HTTPException(
                status_code=400,
                detail="Estado inválido para la cita. Solo se permiten: 'Programada', 'Completada' o 'Cancelada'.",
            )
        return HTTPException(
            status_code=400,
            detail="Uno de los valores incumple las reglas de validación (CHECK) de la base de datos.",
        )

    if isinstance(exc, pg_errors.NotNullViolation):
        if column in REQUIRED_FIELD_LABELS:
            return HTTPException(
                status_code=400,
                detail=f"Faltan campos obligatorios: el campo '{REQUIRED_FIELD_LABELS[column]}' no puede estar vacío.",
            )
        return HTTPException(
            status_code=400,
            detail="Faltan campos obligatorios (pet_id, veterinarian_id, scheduled_at o reason).",
        )

    if isinstance(exc, pg_errors.UniqueViolation):
        return HTTPException(
            status_code=409,
            detail="Conflicto de duplicidad: ya existe un registro con esos datos únicos.",
        )

    if isinstance(exc, pg_errors.StringDataRightTruncation):
        return HTTPException(
            status_code=400,
            detail="Uno de los textos supera la longitud máxima permitida (el motivo admite máximo 200 caracteres).",
        )

    if isinstance(exc, (pg_errors.InvalidTextRepresentation, pg_errors.InvalidDatetimeFormat)):
        return HTTPException(
            status_code=400,
            detail="Formato de dato inválido: verifica que los IDs sean números enteros y la fecha sea válida.",
        )

    if isinstance(exc, pg_errors.InsufficientPrivilege):
        return HTTPException(
            status_code=403,
            detail="Permiso denegado: el usuario de aplicación (vetcare_app) no tiene autorización para esta operación.",
        )

    if isinstance(exc, (OperationalError, InterfaceError)):
        return HTTPException(
            status_code=503,
            detail="No fue posible conectar con la base de datos en Neon. Intenta nuevamente en unos segundos.",
        )

    return HTTPException(
        status_code=500,
        detail="Error interno inesperado al ejecutar la operación en la base de datos.",
    )