from fastapi import FastAPI, WebSocket, Depends
from fastapi.middleware.cors import CORSMiddleware

from app.routes.documents import router as document_router
from app.routes.ws_documents import websocket_document_endpoint
from app.db import init_db, get_db


app = FastAPI(title="Real-Time Collaborative Editor")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await init_db()

app.include_router(document_router)


@app.websocket("/ws/{doc_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    doc_id: int,
    db=Depends(get_db),
):
    await websocket_document_endpoint(websocket, doc_id, db)
