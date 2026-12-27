
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.database import SessionLocal
from app.ball_model import Ball
from app.websocket_manager import manager

router = APIRouter()


@router.websocket("/ws")
async def match_websocket(websocket: WebSocket):

    match_id = websocket.query_params.get("matchId", "demo")

    if match_id != "demo":
        await websocket.close(code=1008)
        return

    try:
        since = max(
            0,
            int(websocket.query_params.get("since", "0"))
        )
    except ValueError:
        await websocket.close(code=1008)
        return

    db = SessionLocal()
    lock = manager.get_lock(match_id)

    try:
        await websocket.accept()

        # Replay previous deliveries without broadcast interference
        async with lock:

            balls = (
                db.query(Ball)
                .filter(
                    Ball.match_id == match_id,
                    Ball.seq > since
                )
                .order_by(Ball.seq.asc())
                .all()
            )

            last_seq = since

            for ball in balls:
                message = {
                    "type": "ball",
                    "seq": ball.seq,
                    "match_cycle": ball.match_cycle,
                    "innings": ball.innings,
                    "over": ball.over_number,
                    "ball": ball.ball_number,
                    "batsman_runs": ball.batsman_runs,
                    "extras": ball.extras,
                    "total_runs": ball.total_runs,
                    "is_legal": ball.is_legal,
                    "is_wicket": ball.is_wicket,
                    "wicket_type": ball.wicket_type,
                    "commentary": ball.commentary
                }

                await websocket.send_json(message)
                last_seq = ball.seq

            # Register after replay to avoid duplicate messages
            manager.register(
                websocket,
                match_id,
                last_seq
            )

        # Keep connection alive
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    except Exception as error:
        print("WebSocket error:", error)

    finally:
        manager.disconnect(websocket, match_id)
        db.close()
