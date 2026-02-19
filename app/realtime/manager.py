import asyncio
from typing import Any

from fastapi import WebSocket


class ChannelHub:
    def __init__(self) -> None:
        self._connections: dict[str, list[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, channel: str, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._connections.setdefault(channel, []).append(websocket)

    async def disconnect(self, channel: str, websocket: WebSocket) -> None:
        async with self._lock:
            clients = self._connections.get(channel, [])
            if websocket in clients:
                clients.remove(websocket)
            if not clients:
                self._connections.pop(channel, None)

    async def broadcast(self, channel: str, payload: Any) -> None:
        async with self._lock:
            clients = list(self._connections.get(channel, []))
        for websocket in clients:
            try:
                await websocket.send_json(payload)
            except RuntimeError:
                await self.disconnect(channel, websocket)


order_hub = ChannelHub()
drone_hub = ChannelHub()
