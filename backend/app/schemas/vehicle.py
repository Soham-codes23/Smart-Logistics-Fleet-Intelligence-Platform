from pydantic import BaseModel
from typing import Optional
from app.models.vehicle import VehicleStatus
import uuid

class VehicleBase(BaseModel):
    license_plate: str
    make: str
    model: str
    capacity_kg: float
    status: Optional[VehicleStatus] = VehicleStatus.AVAILABLE

class VehicleCreate(VehicleBase):
    pass

class VehicleUpdate(BaseModel):
    license_plate: Optional[str] = None
    make: Optional[str] = None
    model: Optional[str] = None
    capacity_kg: Optional[float] = None
    status: Optional[VehicleStatus] = None
    current_driver_id: Optional[uuid.UUID] = None

class VehicleResponse(VehicleBase):
    id: uuid.UUID
    current_driver_id: Optional[uuid.UUID] = None

    class Config:
        from_attributes = True
