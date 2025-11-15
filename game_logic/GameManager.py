from .Game import Game
from fastapi import WebSocket
from typing import List, Optional
from .Messages import *

class GameManager:
    
    def __init__(self):
        self.games: List[Game] = []
        self.pending_user: Optional[WebSocket] = None
        self.users: List[WebSocket] = []
    
    async def add_user(self, websocket: WebSocket):
        self.users.append(websocket)


    async def remove_user(self, websocket:WebSocket):
        if websocket in self.users:
            self.users.remove(websocket)
    
    async def handle_message(self, websocket: WebSocket, data):
        message = data

        if(message["type"] == INIT_GAME):
            if(self.pending_user):
                game = Game(self.pending_user, websocket)
                self.games.append(game)
                self.pending_user = None
                await game.declare_color()
                print("Game initialized")
            else:
                self.pending_user = websocket
                print("Pending user initialized")

        elif(message["type"] == MAKE_MOVE):
            game = next(g for g in self.games if g.black == websocket or g.white == websocket) or None
            if game:
                await game.make_move(websocket, message["move"])
        
        elif(message["type"] == ABORT_GAME):
            game = next(g for g in self.games if g.white == websocket or g.black == websocket) or None
            if game:
                await game.abort_game(websocket)


