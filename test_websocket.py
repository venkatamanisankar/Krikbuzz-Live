import asyncio
import websockets
import json


async def test_websocket():
    # Reconnect from sequence 589
    url = "ws://127.0.0.1:8080/ws?matchId=demo&since=589"

    async with websockets.connect(url) as websocket:
        print("Connected! Testing missed delivery replay...")

        for _ in range(5):
            message = await asyncio.wait_for(
                websocket.recv(),
                timeout=10
            )

            data = json.loads(message)

            if data.get("type") == "ball":
                print(
                    f"Sequence: {data['seq']} | "
                    f"Innings: {data['innings']} | "
                    f"Over: {data['over']} | "
                    f"Ball: {data['ball']}"
                )
            else:
                print("Event:", data)


asyncio.run(test_websocket())