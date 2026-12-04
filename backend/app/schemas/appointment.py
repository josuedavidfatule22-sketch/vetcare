from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class AppointmentBase(BaseModel):
    pet_id: int = Field(..., gt=0, description="ID de la mascota")
    veterinarian_id: int = Field(..., gt=0, description="ID del veterinario")
    scheduled_at: datetime = Field(..., description="Fecha y hora programada de la cita")
    reason: str = Field(..., min_length=3, max_length=200, description="Motivo de la consulta")
    notes: Optional[str] = Field(default=None, max_length=1000, description="Notas adicionales")


class AppointmentCreate(AppointmentBase):
    """El estado arranca por defecto en 'Programada' desde la base de datos."""
    pass


class AppointmentUpdate(AppointmentBase):
    """No incluye 'status' para proteger la regla de transición controlada."""
    pass


class AppointmentStatusPatch(BaseModel):
    status: Literal["Completada", "Cancelada"]