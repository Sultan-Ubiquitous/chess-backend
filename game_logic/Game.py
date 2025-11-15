from fastapi import WebSocket
from datetime import datetime, timedelta
import chess
import random

class Game:
    def __init__(self, player1: WebSocket, player2: WebSocket):
        if random.choice([True, False]):
            self.white = player1
            self.black = player2
        else:
            self.black = player1
            self.white = player2
        
        self.board = chess.Board()
       
    async def abort_game(self, player: WebSocket):
        color = self.get_player_color(player)
        await self.black.send_json({
            "type": "game_over",
            "msg": f"Game is over, {color} resigned.",
            "reason": "resignation",
            "winner": "black" if color == "white" else "white"
        })
        await self.white.send_json({
            "type": "game_over",
            "msg": f"Game is over, {color} resigned.",
            "reason": "resignation",
            "winner": "black" if color == "white" else "white"
        })


    async def declare_color(self):
        await self.black.send_json({
            "type": "game_start",
            "color": "black",
            "msg": "You are black"
        })
        await self.white.send_json({
            "type": "game_start",
            "color": "white",
            "msg": "You are white"
        })

        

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

        if board.is_check():
            return {"is_over": False, "msg": "check", "winner": None}
        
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



    async def make_move(self, websocket: WebSocket, move_uci: str):
        status = self.get_game_status()

        if status["is_over"]:
            await self.black.send_json({"valid_move":False, "msg": f"Game over:{status['msg']}", "winner":status["winner"]})
            await self.white.send_json({"valid_move":False, "msg": f"Game over:{status['msg']}", "winner":status["winner"]})
            return

        if not self.is_players_turn(websocket):
            await websocket.send_json({
                "valid_move": False,
                "msg": "Not your turn"
            })
            return

        try:
            move = chess.Move.from_uci(move_uci)
        except ValueError:
            await websocket.send_json({
                "type": "move_response",
                "valid_move": False,
                "msg": "Invalid move format"
            })
            return
        
        if move not in self.board.legal_moves:
            await websocket.send_json({
                "type": "move_response",
                "valid_move": False,
                "msg": "Illegal move"
            })
            return

        self.board.push(move)
        player_color = self.get_player_color(websocket)

        move_data = {
            "type": "move_made",
            "valid_move": True,
            "move": move_uci,
            "color": player_color,
            "fen": self.board.fen(),
            "is_check": status["msg"] == "check",
            "turn": "white" if self.board.turn == chess.WHITE else "black"
        }

        await self.black.send_json(move_data)
        await self.white.send_json(move_data)
        
        if status["is_over"]:
            game_over_data = {
                "type": "game_over",
                "msg": f"Game over: {status['msg']}",
                "reason": status["msg"],
                "winner": status["winner"]
            }
            await self.black.send_json(game_over_data)
            await self.white.send_json(game_over_data)

        

