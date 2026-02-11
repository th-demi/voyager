from fastapi import APIRouter

from app.api.v1 import auth, destinations, itinerary, optimization, realtime, trips, users, websocket

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(users.router, prefix="/users", tags=["Users"])
router.include_router(trips.router, prefix="/trips", tags=["Trips"])
router.include_router(itinerary.router, prefix="/itinerary", tags=["Itinerary"])
router.include_router(destinations.router, prefix="/destinations", tags=["Destinations"])
router.include_router(optimization.router, prefix="/optimize", tags=["Optimization"])
router.include_router(realtime.router, prefix="/realtime", tags=["Real-time"])
router.include_router(websocket.router, prefix="/ws", tags=["WebSocket"])