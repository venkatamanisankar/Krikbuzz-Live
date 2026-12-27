import asyncio
import json
import websockets


async def test_websocket():
    uri = "ws://127.0.0.1:8080/ws?matchId=demo&since=1247"

    async with websockets.connect(uri) as websocket:
        print("Connected to Krikbuzz WebSocket")

        for _ in range(5):
            message = json.loads(await websocket.recv())

            print("\nSequence:", message.get("seq"))
            print("Runs:", message.get("total_runs"))
            print("Commentary:", message.get("commentary"))


asyncio.run(test_websocket())
