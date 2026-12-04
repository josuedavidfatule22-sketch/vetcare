from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status
from app.repositories.appointment import AppointmentRepository
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentStatusPatch,
    AppointmentUpdate,
)
from app.utils.errors import handle_pg_error

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.get("")
def list_appointments(
    q: Optional[str] = Query(default=None, description="Buscar por mascota, dueño, veterinario o motivo"),
    status_filter: Optional[str] = Query(default=None, alias="status", description="Filtrar por estado exacto"),
):
    try:
        return AppointmentRepository.get_all(q=q, status=status_filter)
    except Exception as exc:
        raise handle_pg_error(exc)


@router.get("/{appointment_id}")
def get_appointment(appointment_id: int):
    try:
        row = AppointmentRepository.get_by_id(appointment_id)
    except Exception as exc:
        raise handle_pg_error(exc)

    if not row:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")
    return row


@router.post("", status_code=status.HTTP_201_CREATED)
def create_appointment(payload: AppointmentCreate):
    try:
        return AppointmentRepository.create(
            pet_id=payload.pet_id,
            veterinarian_id=payload.veterinarian_id,
            scheduled_at=payload.scheduled_at,
            reason=payload.reason,
            notes=payload.notes,
        )
    except Exception as exc:
        raise handle_pg_error(exc)


@router.put("/{appointment_id}")
def update_appointment(appointment_id: int, payload: AppointmentUpdate):
    try:
        row = AppointmentRepository.update(
            appointment_id=appointment_id,
            pet_id=payload.pet_id,
            veterinarian_id=payload.veterinarian_id,
            scheduled_at=payload.scheduled_at,
            reason=payload.reason,
            notes=payload.notes,
        )
    except Exception as exc:
        raise handle_pg_error(exc)

    if not row:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")
    return row


@router.patch("/{appointment_id}/status")
def patch_appointment_status(appointment_id: int, payload: AppointmentStatusPatch):
    try:
        updated = AppointmentRepository.update_status(
            appointment_id=appointment_id,
            new_status=payload.status,
        )
        if updated:
            return updated

        current_status = AppointmentRepository.get_status(appointment_id)
    except Exception as exc:
        raise handle_pg_error(exc)

    if current_status is None:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")

    raise HTTPException(
        status_code=409,
        detail="Solo se puede cambiar una cita programada.",
    )


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: int):
    try:
        deleted = AppointmentRepository.delete(appointment_id)
    except Exception as exc:
        raise handle_pg_error(exc)

    if not deleted:
        raise HTTPException(status_code=404, detail="Cita no encontrada.")