from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.api import deps
from app.models.user import User
from app.models.shipment import Shipment
from app.schemas.shipment import ShipmentCreate, ShipmentUpdate, ShipmentResponse

router = APIRouter()

@router.get("/", response_model=List[ShipmentResponse])
async def read_shipments(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """Retrieve shipments. Admin sees all, drivers see their own."""
    if current_user.role.value == "ADMIN":
        result = await db.execute(select(Shipment))
    else:
        result = await db.execute(select(Shipment).where(Shipment.driver_id == current_user.id))
    return result.scalars().all()

@router.post("/", response_model=ShipmentResponse, status_code=status.HTTP_201_CREATED)
async def create_shipment(
    shipment_in: ShipmentCreate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_admin)
):
    """Create a new shipment (Admin only)."""
    result = await db.execute(select(Shipment).where(Shipment.tracking_number == shipment_in.tracking_number))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Shipment with this tracking number already exists.")
    
    shipment = Shipment(**shipment_in.model_dump())
    db.add(shipment)
    await db.commit()
    await db.refresh(shipment)
    return shipment

@router.get("/{shipment_id}", response_model=ShipmentResponse)
async def read_shipment(
    shipment_id: uuid.UUID,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """Get a specific shipment by ID."""
    result = await db.execute(select(Shipment).where(Shipment.id == shipment_id))
    shipment = result.scalars().first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
        
    if current_user.role.value != "ADMIN" and shipment.driver_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this shipment")
        
    return shipment

@router.patch("/{shipment_id}", response_model=ShipmentResponse)
async def update_shipment(
    shipment_id: uuid.UUID,
    shipment_in: ShipmentUpdate,
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """Update a shipment (Admin can update all, Drivers can only update status)."""
    result = await db.execute(select(Shipment).where(Shipment.id == shipment_id))
    shipment = result.scalars().first()
    if not shipment:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    if current_user.role.value != "ADMIN":
        if shipment.driver_id != current_user.id:
            raise HTTPException(status_code=403, detail="Not authorized to update this shipment")
        # Drivers can only update status
        update_data = shipment_in.model_dump(exclude_unset=True)
        if set(update_data.keys()) - {"status"}:
            raise HTTPException(status_code=403, detail="Drivers can only update shipment status")
    else:
        update_data = shipment_in.model_dump(exclude_unset=True)
        
    for field, value in update_data.items():
        setattr(shipment, field, value)
        
    await db.commit()
    await db.refresh(shipment)
    return shipment
