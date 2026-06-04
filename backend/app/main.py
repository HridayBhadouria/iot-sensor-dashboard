"""FastAPI application: REST endpoints, a WebSocket live feed and stats.

Run it with:

    uvicorn app.main:app --reload

Interactive API docs are available at /docs.
"""

from __future__ import annotations

import asyncio
import json

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from .config import CORS_ORIGINS
from .models import Reading, ReadingIn, SensorStat
from .storage import Storage

app = FastAPI(
    title="IoT Sensor Dashboard API",
    version="1.0.0",
    description="Ingest, store and stream IoT sensor readings with threshold alerts.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

storage = Storage()


class ConnectionManager:
    """Tracks open WebSocket clients and broadcasts readings to them."""

    def __init__(self) -> None:
        self._clients: list[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self._clients.append(ws)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self._clients:
            self._clients.remove(ws)

    async def broadcast(self, payload: dict) -> None:
        dead: list[WebSocket] = []
        for client in self._clients:
            try:
                await client.send_text(json.dumps(payload))
            except Exception:
                dead.append(client)
        for client in dead:
            self.disconnect(client)


manager = ConnectionManager()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "readings": storage.count()}


@app.post("/api/readings", response_model=Reading, status_code=201)
async def create_reading(reading: ReadingIn) -> Reading:
    saved = storage.add(reading)
    await manager.broadcast(saved.to_payload())
    return saved


@app.get("/api/readings", response_model=list[Reading])
def list_readings(limit: int = 50, sensor: str | None = None) -> list[Reading]:
    return storage.latest(limit=limit, sensor=sensor)


@app.get("/api/alerts", response_model=list[Reading])
def list_alerts(limit: int = 100) -> list[Reading]:
    return [r for r in storage.latest(limit=limit) if r.alert]


@app.get("/api/stats", response_model=list[SensorStat])
def stats() -> list[SensorStat]:
    return storage.stats()


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket) -> None:
    await manager.connect(ws)
    try:
        while True:
            # No inbound messages expected; keep the coroutine alive.
            await asyncio.sleep(60)
    except WebSocketDisconnect:
        manager.disconnect(ws)
