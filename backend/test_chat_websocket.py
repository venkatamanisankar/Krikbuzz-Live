import asyncio
import json
import websockets


async def test_chat_websocket():
    url = "ws://127.0.0.1:8080/ws?matchId=demo&since=999999"

    async with websockets.connect(url) as websocket:
        print("Connected! Waiting for chat messages...")

        while True:
            message = await asyncio.wait_for(
                websocket.recv(),
                timeout=60
            )

            data = json.loads(message)

            if data.get("type") == "chat":
                print("CHAT MESSAGE RECEIVED:")
                print(json.dumps(data, indent=4))


asyncio.run(test_chat_websocket())
