from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.models import Document, DocumentHistory
from app.ws_manager import manager   


async def websocket_document_endpoint(
    websocket: WebSocket,
    doc_id: int,
    db: AsyncSession,
):
   

    result = await db.execute(
        select(Document).where(Document.id == doc_id)
    )
    document = result.scalar_one_or_none()

    if not document:
        await websocket.accept()
        await websocket.send_json({
            "type": "ERROR",
            "message": "Document does not exist"
        })
        await websocket.close()
        return

   

    await manager.connect(doc_id, websocket)

    # Presence update on connect
    await manager.broadcast(
        doc_id,
        {
            "type": "PRESENCE",
            "count": manager.count(doc_id),
        },
    )

    try:
        while True:
            data = await websocket.receive_json()
            print("WS RECEIVED:", data)

            if data.get("type") != "EDIT":
                continue

            new_content = data.get("content")
            client_version = data.get("version")

          


            result = await db.execute(
                select(Document).where(Document.id == doc_id)
            )
            document = result.scalar_one()

            current_version = document.version

           

            if client_version != current_version:
                await websocket.send_json({
                    "type": "CONFLICT",
                    "message": "Document version is stale. Please reload."
                })
                await db.rollback()
                continue

           

            new_version = current_version + 1

            await db.execute(
                update(Document)
                .where(Document.id == doc_id)
                .values(
                    content=new_content,
                    version=new_version,
                )
            )

            history = DocumentHistory(
                doc_id=doc_id,
                action="Edited document",
                snapshot=new_content,
            )
            db.add(history)

            await db.commit()

           


            await manager.broadcast(
                doc_id,
                {
                    "type": "UPDATE",
                    "content": new_content,
                    "version": new_version,
                },
            )

    except WebSocketDisconnect:
        manager.disconnect(doc_id, websocket)

        await manager.broadcast(
            doc_id,
            {
                "type": "PRESENCE",
                "count": manager.count(doc_id),
            },
        )

    except Exception as e:

        import traceback
        traceback.print_exc()

        manager.disconnect(doc_id, websocket)

        await manager.broadcast(
            doc_id,
            {
                "type": "PRESENCE",
                "count": manager.count(doc_id),
            },
        )

        await websocket.close()