from typing import Dict, Set
from fastapi import WebSocket

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, Set[WebSocket]] = {}

    async def connect(self, doc_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.setdefault(doc_id, set()).add(websocket)

    def disconnect(self, doc_id: int, websocket: WebSocket):
        if doc_id in self.active_connections:
            self.active_connections[doc_id].discard(websocket)
            if not self.active_connections[doc_id]:
                del self.active_connections[doc_id]

    def count(self, doc_id: int) -> int:
        return len(self.active_connections.get(doc_id, []))

    async def broadcast(self, doc_id: int, message: dict):
        for ws in list(self.active_connections.get(doc_id, [])):
            await ws.send_json(message)



manager = ConnectionManager()
