from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Smart Logistics & Fleet Intelligence API",
    description="Backend API for managing logistics, fleets, and real-time tracking.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.core.config import settings
from app.api.auth import router as auth_router
from app.api.vehicles import router as vehicles_router
from app.api.shipments import router as shipments_router
from app.api.websockets import router as ws_router
from app.api.analytics import router as analytics_router

app.include_router(auth_router, prefix=settings.API_V1_STR + "/auth", tags=["auth"])
app.include_router(vehicles_router, prefix=settings.API_V1_STR + "/vehicles", tags=["vehicles"])
app.include_router(shipments_router, prefix=settings.API_V1_STR + "/shipments", tags=["shipments"])
app.include_router(analytics_router, prefix=settings.API_V1_STR + "/analytics", tags=["analytics"])
app.include_router(ws_router, tags=["websockets"])

@app.get("/")
async def root():
    return {"message": "Welcome to Smart Logistics API"}
