from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


class AppointmentCreate(BaseModel):
    pet_id: int = Field(..., gt=0)
    veterinarian_id: int = Field(..., gt=0)
    scheduled_at: datetime
    reason: str = Field(..., min_length=3, max_length=200)
    notes: Optional[str] = None


class AppointmentUpdate(BaseModel):
    pet_id: int = Field(..., gt=0)
    veterinarian_id: int = Field(..., gt=0)
    scheduled_at: datetime
    reason: str = Field(..., min_length=3, max_length=200)
    notes: Optional[str] = None


class AppointmentStatusPatch(BaseModel):
    status: Literal["Completada", "Cancelada"]
    notes: Optional[str] = None