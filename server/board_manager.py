from constants import *
from piece import Piece

class BoardManager:
    def __init__(self):
        self.pieces = []
        self.__init_pieces()

    def __init_pieces(self):
        row1 = [PieceKind.ROOK, PieceKind.KNIGHT, PieceKind.BISHOP, PieceKind.QUEEN, PieceKind.KING, PieceKind.BISHOP, PieceKind.KNIGHT, PieceKind.ROOK]
        row2 = [PieceKind.PAWN] * 8

        for color in PieceColor:
            square = Square.a1 if color == PieceColor.WHITE else Square.a8
            for piece in row1:
                p = Piece(piece, color, square)
                self.pieces.append(p)
                square = chr(ord(square[0]) + 1) + ("1" if color == PieceColor.WHITE else "8")

            square = Square.a2 if color == PieceColor.WHITE else Square.a7
            for piece in row2:
                p = Piece(piece, color, square)
                self.pieces.append(p)
                square = chr(ord(square[0]) + 1) + ("2" if color == PieceColor.WHITE else "7")

    def get_legal_moves(self, piece):
        return list(filter(lambda move: self.is_legal_move(piece, move), self.get_pseudo_legal_moves(piece)))

    def get_pseudo_legal_moves(self, piece: Piece) -> list[str]:
        moves = []

        if piece.kind != PieceKind.PAWN:
            repeating = DIRECTIONS[piece.kind].repeating
            for direc in DIRECTIONS[piece.kind].directions:
                moves.extend(self.dir_to_moves(direc, piece, repeating))

        else:
            col, row = piece.square[0], int(piece.square[1])
            is_white = piece.color == PieceColor.WHITE
            direc = 1 if is_white else -1

            one_forward = f"{col}{row + direc}"
            if self.is_square_empty(one_forward):
                moves.append(one_forward)
                if (row == 2 and is_white ) or (row == 7 and not is_white):
                         two_forward = f"{col}{row + 2 * direc}"
                         if self.is_square_empty(two_forward):
                             moves.append(two_forward)
            for d_col in [-1, 1]:
                dest_col = chr(ord(col) + d_col)
                dest_row = row + direc
                if self.square_exists(ord(dest_col), dest_row):
                    dest_square = f"{dest_col}{dest_row}"
                    target_piece = self.get_piece_at_square(dest_square)
                    if target_piece and target_piece.color != piece.color:
                        moves.append(dest_square)

        if piece.kind == PieceKind.KING and not piece.moved:
            row = '1' if piece.color == PieceColor.WHITE else '8'
            # Kingside castle
            if (self.is_square_empty(f'f{row}') and
                    self.is_square_empty(f'g{row}')):
                kingside_rook = self.get_piece_at_square(f'h{row}')
                if kingside_rook and kingside_rook.kind == PieceKind.ROOK and not kingside_rook.moved:
                    moves.append(f'g{row}')  # King moves two squares toward rook

            # Queenside castle
            if (self.is_square_empty(f'd{row}') and
                    self.is_square_empty(f'c{row}') and
                    self.is_square_empty(f'b{row}')):
                queenside_rook = self.get_piece_at_square(f'a{row}')
                if queenside_rook and queenside_rook.kind == PieceKind.ROOK and not queenside_rook.moved:
                    moves.append(f'c{row}')  # King moves two squares toward queenside rook

        return moves

    def is_square_empty(self, square: str):
        return self.get_piece_at_square(square) is None

    def square_exists(self, c, r):
        return 97 <= c <= 104 and 1 <= r <= 8

    def dir_to_moves(self, direc, piece, repeating) -> list[str]:
        col, row = ord(piece.square[0]), int(piece.square[1])
        dest_col = col + direc[1]
        dest_row = row + direc[0]
        moves = []

        while self.square_exists(dest_col, dest_row):
            dest_square = f"{chr(dest_col)}{dest_row}"
            target_piece = self.get_piece_at_square(dest_square)
            if not target_piece:
                moves.append(dest_square)
            elif target_piece.color != piece.color:
                moves.append(dest_square)
                break
            else:
                break
            if not repeating: break
            dest_col += direc[1]
            dest_row += direc[0]

        return moves

    def get_piece_at_square(self, square: str):
        for piece in self.pieces:
            if piece.square == square:
                return piece
        return None

    def is_legal_move(self, piece: Piece, dest_square: str) -> bool:
        original_square = piece.square
        captured = self.get_piece_at_square(dest_square)

        # Castling special case
        if piece.kind == PieceKind.KING and abs(ord(dest_square[0]) - ord(original_square[0])) == 2:
            if piece.moved: return False
            row = original_square[1]
            king_path = []
            rook_square = ""

            if dest_square[0] == 'g':  # Kingside
                king_path = [f"f{row}", f"g{row}"]
                rook_square = f"h{row}"
            elif dest_square[0] == 'c':  # Queenside
                king_path = [f"d{row}", f"c{row}"]
                rook_square = f"a{row}"

            rook = self.get_piece_at_square(rook_square)
            if not rook or rook.kind.value != PieceKind.ROOK.value or rook.moved:
                return False

            # Check each square king crosses is not under attack
            for square in king_path:
                piece.square = square
                if self.is_king_in_check(piece.color):
                    piece.square = original_square
                    return False

            piece.square = original_square

        # Simulate move
        piece.square = dest_square
        if captured:
            self.pieces.remove(captured)
        in_check = self.is_king_in_check(piece.color)

        # Undo move
        piece.square = original_square
        if captured:
            self.pieces.append(captured)

        return not in_check

    def is_king_in_check(self, color):
        king = next((p for p in self.pieces if p.kind == PieceKind.KING and p.color == color), None)
        if not king:
            return False

        for enemy in self.pieces:
            if enemy.color != color:
                for move in self.get_pseudo_legal_moves(enemy):
                    if move == king.square:
                        return True
        return False

    def is_checkmated(self, color):
        for piece in self.pieces:
            if piece.color.value == color.value:
                if self.get_legal_moves(piece):
                    return False
        return True

    def req_move(self, params):
        piece = self.get_piece_at_square(params[0])
        dest_square = params[1]
        can_move = dest_square in self.get_legal_moves(piece)
        return can_move, piece