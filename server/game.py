import random
from constants import *
from player import Player
from board_manager import BoardManager

class Game:
    global_game_id = 0
    def __init__(self, player1: Player, player2: Player):
        self.player1 = player1
        self.player2 = player2
        self.game_id = Game.global_game_id
        self.manager = BoardManager()
        self.turn = None
        self.set_color()
        Game.global_game_id += 1

    def set_color(self):
        rolled = random.randint(0, 1)
        if rolled == 1:
            self.player1.color = PieceColor.BLACK
            self.player2.color = PieceColor.WHITE
            self.turn = self.player2
        else:
            self.player1.color = PieceColor.WHITE
            self.player2.color = PieceColor.BLACK
            self.turn = self.player1

    def get_piece_legal_moves(self, player: Player, square):
        piece = self.manager.get_piece_at_square(square)
        legal_moves = self.manager.get_legal_moves(piece)
        return legal_moves

    def move_request(self, player, params):
        can_move, piece = self.manager.req_move(params)
        can_move = can_move and self.turn.color.value == player.color.value and piece.color.value == player.color.value
        if can_move:
            start_square, end_square = params[0], params[1]
            self.__handle_eaten(end_square)
            piece.square = end_square
            self.handle_castle(piece, start_square, end_square)
            self.handle_promotion(piece, end_square)

        is_checked = self.manager.is_king_in_check(PieceColor.BLACK if player.color == PieceColor.WHITE else PieceColor.WHITE)
        is_checkmated = self.manager.is_checkmated(PieceColor.BLACK if player.color == PieceColor.WHITE else PieceColor.WHITE)
        return can_move, is_checked, is_checkmated

    def __handle_eaten(self, end_square):
        target = self.manager.get_piece_at_square(end_square)
        if not target: return
        self.manager.pieces.remove(target)

    def handle_castle(self, piece, start_square: str, end_square: str):
        if piece.kind.value == PieceKind.ROOK.value:
            piece.moved = True
        if piece.kind.value != PieceKind.KING.value: return
        piece.moved = True

        # Detect castling based on the king moving two squares horizontally
        col_diff = abs(ord(start_square[0]) - ord(end_square[0]))
        if col_diff != 2:
            return  # Not castling

        row = start_square[1]

        if end_square[0] == 'g':  # Kingside castle
            rook = self.manager.get_piece_at_square(f'h{row}')
            if rook and rook.kind == PieceKind.ROOK:
                rook.square = f'f{row}'
                rook.moved = True

        elif end_square[0] == 'c':  # Queenside castle
            rook = self.manager.get_piece_at_square(f'a{row}')
            if rook and rook.kind == PieceKind.ROOK:
                rook.square = f'd{row}'
                rook.moved = True

    def handle_promotion(self, piece, end_square):
        if piece.kind != PieceKind.PAWN:
            return

        last_rank = '8' if piece.color == PieceColor.WHITE else '1'
        if end_square[1] == last_rank:
            piece.kind = PieceKind.QUEEN