import json
from typing import Dict, Set
from uuid import UUID

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.logging import get_logger
from app.core.security import decode_token

logger = get_logger(__name__)
router = APIRouter()

# Connection manager for WebSocket rooms
class ConnectionManager:
    def __init__(self):
        # trip_id -> set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # websocket -> user_id mapping
        self.user_connections: Dict[WebSocket, str] = {}
    
    async def connect(self, websocket: WebSocket, trip_id: str, user_id: str):
        await websocket.accept()
        
        if trip_id not in self.active_connections:
            self.active_connections[trip_id] = set()
        
        self.active_connections[trip_id].add(websocket)
        self.user_connections[websocket] = user_id
        
        logger.info(f"WebSocket connected", trip_id=trip_id, user_id=user_id)
    
    def disconnect(self, websocket: WebSocket, trip_id: str):
        if trip_id in self.active_connections:
            self.active_connections[trip_id].discard(websocket)
            
            # Clean up empty rooms
            if not self.active_connections[trip_id]:
                del self.active_connections[trip_id]
        
        self.user_connections.pop(websocket, None)
        logger.info(f"WebSocket disconnected", trip_id=trip_id)
    
    async def send_to_user(self, websocket: WebSocket, message: dict):
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
    
    async def broadcast_to_trip(self, trip_id: str, message: dict, exclude: WebSocket = None):
        """Broadcast message to all connections in a trip room"""
        if trip_id not in self.active_connections:
            return
        
        disconnected = []
        for connection in self.active_connections[trip_id]:
            if connection == exclude:
                continue
            
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.active_connections[trip_id].discard(conn)
            self.user_connections.pop(conn, None)
    
    async def send_to_user_id(self, trip_id: str, user_id: str, message: dict):
        """Send message to specific user in trip"""
        if trip_id not in self.active_connections:
            return
        
        for connection in self.active_connections[trip_id]:
            if self.user_connections.get(connection) == user_id:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass
                break


manager = ConnectionManager()


@router.websocket("/trip/{trip_id}")
async def trip_websocket(
    websocket: WebSocket,
    trip_id: str,
    token: str = None,
    db: AsyncSession = Depends(get_db)
):
    """
    WebSocket endpoint for real-time trip updates
    """
    # Authenticate
    if not token:
        await websocket.close(code=4001, reason="Authentication required")
        return
    
    payload = decode_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    user_id = payload.get("sub")
    
    # Verify trip access
    from app.services.trip_service import TripService
    trip_service = TripService(db)
    trip = await trip_service.get_trip(UUID(trip_id), UUID(user_id))
    
    if not trip:
        await websocket.close(code=4004, reason="Trip not found")
        return
    
    # Connect
    await manager.connect(websocket, trip_id, user_id)
    
    try:
        # Send initial state
        await websocket.send_json({
            "type": "connected",
            "trip_id": trip_id,
            "message": "Real-time updates active"
        })
        
        # Handle incoming messages
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            msg_type = message.get("type")
            
            if msg_type == "ping":
                await websocket.send_json({"type": "pong"})
            
            elif msg_type == "location_update":
                # Update user location and check for relevant updates
                location = message.get("location")
                # Process location update
                await handle_location_update(trip_id, user_id, location)
            
            elif msg_type == "activity_feedback":
                # Real-time feedback during trip
                feedback = message.get("feedback")
                await handle_feedback(trip_id, user_id, feedback)
            
            elif msg_type == "request_replan":
                # User requests replanning
                reason = message.get("reason")
                await handle_replan_request(websocket, trip_id, user_id, reason)
            
            elif msg_type == "subscribe_disruptions":
                # Subscribe to disruption alerts
                pass  # Already subscribed by being in the room
            
            else:
                await websocket.send_json({
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}"
                })
    
    except WebSocketDisconnect:
        manager.disconnect(websocket, trip_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket, trip_id)


async def handle_location_update(trip_id: str, user_id: str, location: dict):
    """Process location update and send relevant notifications"""
    # Check if near next activity
    # Check for nearby points of interest
    # Update estimated arrival times
    pass


async def handle_feedback(trip_id: str, user_id: str, feedback: dict):
    """Process real-time feedback"""
    # Update user preferences
    # Trigger learning
    pass


async def handle_replan_request(websocket: WebSocket, trip_id: str, user_id: str, reason: str):
    """Handle replanning request"""
    from app.agents.replanning.agent import ReplanningAgent
    
    # Send acknowledgment
    await websocket.send_json({
        "type": "replanning_started",
        "message": "Analyzing your request..."
    })
    
    # Trigger replanning (this would be async/background in production)
    # result = await ReplanningAgent().handle_request(trip_id, user_id, reason)
    
    await websocket.send_json({
        "type": "replanning_options",
        "options": []  # Would be actual options
    })


# Helper functions for broadcasting from other parts of the app
async def notify_disruption(trip_id: str, disruption: dict):
    """Notify all connected clients of a disruption"""
    await manager.broadcast_to_trip(trip_id, {
        "type": "disruption_alert",
        "data": disruption
    })


async def notify_itinerary_update(trip_id: str, changes: dict):
    """Notify clients of itinerary changes"""
    await manager.broadcast_to_trip(trip_id, {
        "type": "itinerary_updated",
        "data": changes
    })


async def notify_optimization_complete(trip_id: str, solutions: list):
    """Notify clients that optimization is complete"""
    await manager.broadcast_to_trip(trip_id, {
        "type": "optimization_complete",
        "data": {"solutions": solutions}
    })