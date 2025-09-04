import websockets
import asyncio
import json
from types import SimpleNamespace

clients = {}

async def game(websocket):
    try:
        async for raw in websocket:
            req = json.loads(raw, object_hook=lambda d: SimpleNamespace(**d))

            # Register or update client
            if req.userId not in clients:
                print(f"[SERVER] Registering {req.userId}")
                clients[req.userId] = {"websocket": websocket, "pos": {"x": req.x, "y": req.y}}
            else:
                clients[req.userId]["pos"] = {"x": req.x, "y": req.y}

            # Build update for all clients
            update = {uid: client["pos"] for uid, client in clients.items()}

            # Broadcast asynchronously to all clients
            for uid, client in clients.items():
                try:
                    asyncio.create_task(client["websocket"].send(json.dumps(update)))
                except Exception as e:
                    print(f"[SERVER] Error sending to {uid}: {e}")


    except websockets.ConnectionClosed:
        print("[SERVER] Client disconnected")
        for uid, client in list(clients.items()):
            if client["websocket"] == websocket:
                print(f"[SERVER] Removing {uid}")
                del clients[uid]

async def main():
    async with websockets.serve(game, "localhost", 8765):
        print("[SERVER] Running on ws://localhost:8765")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())
