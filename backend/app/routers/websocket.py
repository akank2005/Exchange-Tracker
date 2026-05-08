from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.routers.rates import fetch_fx_rates, fetch_crypto_rates
import asyncio
import json

router = APIRouter(tags=["websocket"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, data: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(data))
            except Exception:
                pass

manager = ConnectionManager()

async def broadcast_rates():
    while True:
        try:
            fx_rates = await fetch_fx_rates()
            crypto_rates = await fetch_crypto_rates()
            all_rates = {**fx_rates, **crypto_rates}
            await manager.broadcast({
                "type": "rate_update",
                "rates": all_rates
            })
        except Exception as e:
            print(f"Error fetching rates: {e}")
        await asyncio.sleep(30)

@router.websocket("/ws/rates")
async def websocket_rates(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, listen for client messages
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        manager.disconnect(websocket)