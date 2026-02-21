import asyncio
import websockets
import json

async def test_ws():
    try:
        async with websockets.connect("ws://localhost:8000/ws") as websocket:
            print("Successfully connected!")
            await websocket.send(json.dumps({"type": "chat", "text": "Python"}))
            while True:
                response = await websocket.recv()
                print(f"Received: {response}")
    except Exception as e:
        print(f"Connection failed: {e}")

asyncio.run(test_ws())
