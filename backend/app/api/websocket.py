"""
WebSocket API for Real-time Updates
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from typing import List, Dict
import json

from app.database import get_db

router = APIRouter()


class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates
    """
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.company_connections: Dict[int, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, company_id: int):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        
        if company_id not in self.company_connections:
            self.company_connections[company_id] = []
        self.company_connections[company_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, company_id: int):
        """Remove WebSocket connection"""
        self.active_connections.remove(websocket)
        if company_id in self.company_connections:
            self.company_connections[company_id].remove(websocket)
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send message to specific WebSocket"""
        await websocket.send_text(message)
    
    async def broadcast(self, message: str):
        """Broadcast message to all connections"""
        for connection in self.active_connections:
            await connection.send_text(message)
    
    async def broadcast_to_company(self, message: str, company_id: int):
        """Broadcast message to all connections of a specific company"""
        if company_id in self.company_connections:
            for connection in self.company_connections[company_id]:
                try:
                    await connection.send_text(message)
                except:
                    pass


# Create global connection manager
manager = ConnectionManager()


@router.websocket("/updates/{company_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    company_id: int
):
    """
    WebSocket endpoint for real-time updates
    Clients connect here to receive real-time updates for:
    - Tank stock changes
    - Meter reading updates
    - New sales
    - Invoice updates
    """
    await manager.connect(websocket, company_id)
    
    try:
        while True:
            # Keep connection alive and receive messages
            data = await websocket.receive_text()
            
            # Echo back for heartbeat
            await manager.send_personal_message(f"Received: {data}", websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket, company_id)


async def broadcast_stock_update(company_id: int, tank_id: int, new_stock: float, nozzle_ids: list = None):
    """
    Broadcast tank stock update to all connected clients of the company
    Includes nozzle IDs that use this tank for easy frontend updates
    """
    message = json.dumps({
        "type": "stock_update",
        "tank_id": tank_id,
        "new_stock": new_stock,
        "nozzle_ids": nozzle_ids or []
    })
    await manager.broadcast_to_company(message, company_id)


async def broadcast_meter_reading(company_id: int, nozzle_id: int, meter_id: int, new_reading: float, nozzle_number: str = None, meter_number: str = None):
    """
    Broadcast meter reading update to all connected clients of the company
    """
    message = json.dumps({
        "type": "meter_reading",
        "nozzle_id": nozzle_id,
        "nozzle_number": nozzle_number,
        "meter_id": meter_id,
        "meter_number": meter_number,
        "new_reading": new_reading
    })
    await manager.broadcast_to_company(message, company_id)


async def broadcast_new_sale(company_id: int, sale_data: dict):
    """
    Broadcast new sale to all connected clients of the company
    """
    message = json.dumps({
        "type": "new_sale",
        "sale": sale_data
    })
    await manager.broadcast_to_company(message, company_id)








