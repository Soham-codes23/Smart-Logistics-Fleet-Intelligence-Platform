from pydantic import BaseModel
from typing import Optional
from app.models.shipment import ShipmentStatus
import uuid
from datetime import datetime

class ShipmentBase(BaseModel):
    tracking_number: str
    origin_address: str
    destination_address: str
    status: Optional[ShipmentStatus] = ShipmentStatus.PENDING
    assigned_vehicle_id: Optional[uuid.UUID] = None
    driver_id: Optional[uuid.UUID] = None
    eta: Optional[datetime] = None

class ShipmentCreate(ShipmentBase):
    pass

class ShipmentUpdate(BaseModel):
    status: Optional[ShipmentStatus] = None
    assigned_vehicle_id: Optional[uuid.UUID] = None
    driver_id: Optional[uuid.UUID] = None
    eta: Optional[datetime] = None

class ShipmentResponse(ShipmentBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
