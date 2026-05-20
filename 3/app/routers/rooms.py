from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.room_manager import RoomManager

router = APIRouter(tags=["rooms"])
manager = RoomManager()

@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str, username: str = None):
    if not username or not username.strip():
        await websocket.close(code=1008)
        return
    
    username = username.strip()
    await manager.connect(room_id, username, websocket)
    
    try:
        while True:
            data = await websocket.receive_json()
            
            if "text" in data and len(data["text"]) > 300:
                await websocket.send_json({
                    "type": "error",
                    "detail": "Message is too long"
                })
                continue
            
            await manager.broadcast(room_id, {
                "type": "message",
                "room_id": room_id,
                "username": username,
                "text": data.get("text", "")
            })
    
    except WebSocketDisconnect:
        manager.disconnect(room_id, username)
        await manager.broadcast(room_id, {
            "type": "system",
            "message": f"{username} left the room"
        })

@router.get("/rooms/{room_id}/users")
async def get_room_users(room_id: str):
    return {"room_id": room_id, "users": manager.get_users(room_id)}