from Game import Game
from fastapi import WebSocket
from typing import List, Optional
from Messages import INIT_GAME, MAKE_MOVE

class GameManager:
    
    def __init__(self):
        self.games: List[Game] = []
        self.pending_user: Optional[WebSocket] = None
        self.users: List[WebSocket] = []
    
    async def add_user(self, websocket: WebSocket):
        self.users.append(websocket)
        self._add_handler(websocket)


    async def remove_user(self, websocket:WebSocket):
        if websocket in self.users:
            self.users.remove(websocket)
    
    async def _add_handler(self, websocket: WebSocket):
        message = await websocket.receive_json()

        if(message["type"] == INIT_GAME):
            if(self.pending_user):
                game = Game(self.pending_user, websocket)
                self.games.append(game)
                self.pending_user = None
            else:
                self.pending_user = websocket
        if(message["type"] == MAKE_MOVE):
            game = next(g for g in self.games if g.player1 == websocket or g.player2 == websocket) or None
            if game:
                await game.make_move(websocket, message["move"])


    async def handle_message(self, websocket: WebSocket, message: str):
        return