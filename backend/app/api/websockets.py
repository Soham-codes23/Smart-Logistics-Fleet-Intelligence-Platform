from typing import Dict
import uuid
import json
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.api import deps
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.location import VehicleLocation
from app.db.session import AsyncSessionLocal
import asyncio

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        # Maps vehicle_id -> list of active websockets (subscribers)
        self.active_connections: Dict[str, list[WebSocket]] = {}
        # Admin subscribers to all updates
        self.admin_connections: list[WebSocket] = []

    async def connect_admin(self, websocket: WebSocket):
        await websocket.accept()
        self.admin_connections.append(websocket)
        
    def disconnect_admin(self, websocket: WebSocket):
        if websocket in self.admin_connections:
            self.admin_connections.remove(websocket)

    async def connect_vehicle(self, websocket: WebSocket, vehicle_id: str):
        await websocket.accept()
        if vehicle_id not in self.active_connections:
            self.active_connections[vehicle_id] = []
        self.active_connections[vehicle_id].append(websocket)

    def disconnect_vehicle(self, websocket: WebSocket, vehicle_id: str):
        if vehicle_id in self.active_connections:
            if websocket in self.active_connections[vehicle_id]:
                self.active_connections[vehicle_id].remove(websocket)
            if not self.active_connections[vehicle_id]:
                del self.active_connections[vehicle_id]

    async def broadcast_location(self, vehicle_id: str, location_data: dict):
        message = json.dumps({
            "type": "location_update",
            "vehicle_id": vehicle_id,
            "data": location_data
        })
        
        # Send to specific vehicle subscribers
        if vehicle_id in self.active_connections:
            for connection in self.active_connections[vehicle_id]:
                await connection.send_text(message)
                
        # Send to all admin subscribers
        for admin_conn in self.admin_connections:
            await admin_conn.send_text(message)

manager = ConnectionManager()

@router.websocket("/ws/tracking/{vehicle_id}")
async def vehicle_tracking_endpoint(websocket: WebSocket, vehicle_id: str):
    await manager.connect_vehicle(websocket, vehicle_id)
    try:
        while True:
            data = await websocket.receive_text()
            location_data = json.loads(data)
            
            # Save to DB asynchronously
            asyncio.create_task(save_location_to_db(vehicle_id, location_data))
            
            # Broadcast to admins and subscribers
            await manager.broadcast_location(vehicle_id, location_data)
            
    except WebSocketDisconnect:
        manager.disconnect_vehicle(websocket, vehicle_id)

@router.websocket("/ws/admin")
async def admin_tracking_endpoint(websocket: WebSocket):
    await manager.connect_admin(websocket)
    try:
        while True:
            # Admins just listen, but we need to keep connection open
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_admin(websocket)

async def save_location_to_db(vehicle_id: str, location_data: dict):
    async with AsyncSessionLocal() as session:
        loc = VehicleLocation(
            vehicle_id=uuid.UUID(vehicle_id),
            latitude=location_data.get("lat"),
            longitude=location_data.get("lng")
        )
        session.add(loc)
        await session.commit()
