from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from game_logic.GameManager import GameManager 

app = FastAPI()

game_manager = GameManager()

@app.get("/")
async def get():
    return {"message": "Sup"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await websocket.accept()
    game_manager.add_user(websocket)
    await websocket.send_text("User Connected")

    try:
        while True:
            data = await websocket.receive_json()
            await game_manager.handle_message(websocket, data)

    
    except WebSocketDisconnect:
        game_manager.remove_user(websocket)
        print("Player disconnected")

    

    