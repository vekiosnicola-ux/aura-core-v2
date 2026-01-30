"""WebSocket server for real-time dashboard updates."""

import asyncio
import websockets
import json
from typing import Set, Dict, Any
from datetime import datetime


class DashboardWebSocket:
    """WebSocket server for dashboard real-time updates."""

    def __init__(self, host: str = "localhost", port: int = 8765):
        self.host = host
        self.port = port
        self.clients: Set[websockets.WebSocketServerProtocol] = set()
        self.stats = {
            "total": 0,
            "success_count": 0,
            "total_cost": 0.0,
            "total_consensus": 0.0,
        }

    async def register(self, websocket: websockets.WebSocketServerProtocol):
        """Register a new client."""
        self.clients.add(websocket)
        await self._send_stats(websocket)

    async def unregister(self, websocket: websockets.WebSocketServerProtocol):
        """Unregister a client."""
        self.clients.discard(websocket)

    async def _send_stats(self, websocket: websockets.WebSocketServerProtocol):
        """Send current stats to a client."""
        message = {
            "type": "stats",
            "total": self.stats["total"],
            "success_rate": (self.stats["success_count"] / max(1, self.stats["total"]))
            * 100,
            "avg_cost": self.stats["total_cost"] / max(1, self.stats["total"]),
            "avg_consensus": (
                self.stats["total_consensus"] / max(1, self.stats["total"])
            )
            * 100,
        }
        await websocket.send(json.dumps(message))

    async def broadcast_stats(self):
        """Broadcast stats to all clients."""
        if self.clients:
            message = {
                "type": "stats",
                "total": self.stats["total"],
                "success_rate": (
                    self.stats["success_count"] / max(1, self.stats["total"])
                )
                * 100,
                "avg_cost": self.stats["total_cost"] / max(1, self.stats["total"]),
                "avg_consensus": (
                    self.stats["total_consensus"] / max(1, self.stats["total"])
                )
                * 100,
            }
            await asyncio.gather(
                *[client.send(json.dumps(message)) for client in self.clients],
                return_exceptions=True,
            )

    async def broadcast_activity(self, message: str):
        """Broadcast activity to all clients."""
        if self.clients:
            data = {
                "type": "activity",
                "timestamp": datetime.now().strftime("%H:%M:%S"),
                "message": message,
            }
            await asyncio.gather(
                *[client.send(json.dumps(data)) for client in self.clients],
                return_exceptions=True,
            )

    async def handler(self, websocket: websockets.WebSocketServerProtocol, path: str):
        """Handle WebSocket connections."""
        await self.register(websocket)
        try:
            await websocket.wait_closed()
        finally:
            await self.unregister(websocket)

    def update_stats(self, success: bool, cost: float, consensus: float):
        """Update orchestration stats."""
        self.stats["total"] += 1
        if success:
            self.stats["success_count"] += 1
        self.stats["total_cost"] += cost
        self.stats["total_consensus"] += consensus

    async def start(self):
        """Start the WebSocket server."""
        async with websockets.serve(self.handler, self.host, self.port):
            print(f"WebSocket server started on ws://{self.host}:{self.port}")
            await asyncio.Future()  # Run forever
