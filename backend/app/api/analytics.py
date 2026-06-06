from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.api import deps
from app.models.user import User, UserRole
from app.models.vehicle import Vehicle, VehicleStatus
from app.models.shipment import Shipment, ShipmentStatus

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_analytics(
    db: AsyncSession = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_admin)
):
    """Get aggregated analytics for the admin dashboard."""
    
    # 1. Total Drivers
    drivers_result = await db.execute(select(func.count()).select_from(User).where(User.role == UserRole.DRIVER))
    total_drivers = drivers_result.scalar() or 0

    # 2. Total Vehicles & Active Vehicles
    vehicles_result = await db.execute(select(Vehicle.status, func.count()).group_by(Vehicle.status))
    vehicle_counts = dict(vehicles_result.all())
    total_vehicles = sum(vehicle_counts.values())
    active_vehicles = vehicle_counts.get(VehicleStatus.ON_ROUTE, 0)

    # 3. Deliveries Overview
    shipments_result = await db.execute(select(Shipment.status, func.count()).group_by(Shipment.status))
    shipment_counts = dict(shipments_result.all())
    total_shipments = sum(shipment_counts.values())
    delivered_shipments = shipment_counts.get(ShipmentStatus.DELIVERED, 0)
    
    success_rate = (delivered_shipments / total_shipments * 100) if total_shipments > 0 else 0

    return {
        "stats": {
            "total_drivers": total_drivers,
            "total_vehicles": total_vehicles,
            "active_vehicles": active_vehicles,
            "total_shipments": total_shipments,
            "success_rate": round(success_rate, 1)
        },
        "shipment_status_distribution": [
            {"name": status.value, "value": count} for status, count in shipment_counts.items()
        ]
    }
