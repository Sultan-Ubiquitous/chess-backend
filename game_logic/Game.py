from fastapi import WebSocket
from datetime import datetime, timedelta
import chess
import random

class Game:
    def __init__(self, player1: WebSocket, player2: WebSocket, timed_game: bool):
        if random.choice([True, False]):
            self.white = player1
            self.black = player2
        else:
            self.black = player1
            self.white = player2
        self.timed_game = timed_game
        self.board = chess.Board()
        self.start_time = datetime.now()
    
    def get_game_status(self):
        board = self.board

        if board.is_checkmate():
            winner = "black" if board.turn else "white"
            return {"is_over": True, "msg": "checkmate", "winner": winner}

        if board.is_stalemate():
            return {"is_over": True, "msg": "stalemate", "winner": None}
        
        if board.is_insufficient_material():
            return {"is_over": True, "msg": "insufficient_material", "winner": None}
        
        if board.is_seventyfive_moves():
            return {"is_over": True, "msg": "seventy_five_move_rule", "winner": None}
        
        if board.is_fivefold_repetition():
            return {"is_over": True, "msg": "fivefold_repetition", "winner": None}

        if self.timed_game and (datetime.now() - self.start_time >= timedelta(minutes=5)):
            return {"is_over": True, "msg": "time_up", "winner": None}

        return {"is_over": False, "msg": "ongoing", "winner": None}


    def get_player_color(self, websocket: WebSocket) -> str:
        if websocket == self.white:
            return "white"
        elif websocket == self.black:
            return "black"
        else: 
            return None


    def is_players_turn(self, websocket: WebSocket) -> bool:
        color = self.get_player_color(websocket)
        if color == "white" and self.board.turn:
            return True
        if color == "black" and not self.board.turn:
            return True
        return False



    def make_move(self, websocket: WebSocket, move_uci: str):
        status = self.get_game_status()

        if status["is_over"]:
            return {"valid_move":False, "msg":f"Game over:{status["msg"]}", "winner":status["winner"]}
        

        if not self.is_players_turn(websocket):
            return {"valid_move": False, "msg": "Not your turn"}
        try:
            move = chess.Move.from_uci(move_uci)
        except ValueError:
            return{"valid_move": False, "msg": "Invalid move format"}
    
        if move in self.board.legal_moves:
            self.board.push(move)
            return {"valid_move": True,"msg":"Valid Move"}
        else: 
            return {"valid_move": False,"msg":"Illegal Move"}
        


    

