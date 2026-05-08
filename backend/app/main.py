from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, Base
from .routers.auth import router as auth_router
from .routers.rates import router as rates_router
from .routers.alerts import router as alerts_router
from .routers.websocket import router as websocket_router
from .routers import websocket
import asyncio

# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Exchange Rate Tracker", version="1.0.0")

# CORS — allows React frontend to talk to FastAPI backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include all routers
app.include_router(auth_router)
app.include_router(rates_router)
app.include_router(alerts_router)
app.include_router(websocket_router)

@app.on_event("startup")
async def startup_event():
    # Start background task for broadcasting rates
    asyncio.create_task(websocket.broadcast_rates())

@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}