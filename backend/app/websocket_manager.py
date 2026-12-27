
import asyncio
from fastapi import WebSocket
from typing import Dict, List


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
        self.last_sequences: Dict[WebSocket, int] = {}
        self.match_locks: Dict[str, asyncio.Lock] = {}

    def get_lock(self, match_id: str):
        if match_id not in self.match_locks:
            self.match_locks[match_id] = asyncio.Lock()

        return self.match_locks[match_id]

    def register(
        self,
        websocket: WebSocket,
        match_id: str,
        last_seq: int = 0
    ):
        if match_id not in self.active_connections:
            self.active_connections[match_id] = []

        self.active_connections[match_id].append(websocket)
        self.last_sequences[websocket] = last_seq

    def disconnect(self, websocket: WebSocket, match_id: str):
        if match_id in self.active_connections:
            if websocket in self.active_connections[match_id]:
                self.active_connections[match_id].remove(websocket)

            if not self.active_connections[match_id]:
                del self.active_connections[match_id]

        self.last_sequences.pop(websocket, None)

    async def connect(self, websocket: WebSocket, match_id: str):
        await websocket.accept()

        lock = self.get_lock(match_id)

        async with lock:
            self.register(websocket, match_id)

    async def broadcast(self, match_id: str, message: dict):
        lock = self.get_lock(match_id)

        async with lock:
            connections = self.active_connections.get(match_id, [])

            for connection in connections.copy():
                try:
                    seq = message.get("seq")

                    # Prevent duplicate ball deliveries
                    if isinstance(seq, int):
                        last_seq = self.last_sequences.get(connection, 0)

                        if seq <= last_seq:
                            continue

                    await connection.send_json(message)

                    if isinstance(seq, int):
                        self.last_sequences[connection] = seq

                except Exception:
                    self.disconnect(connection, match_id)


manager = ConnectionManager()
