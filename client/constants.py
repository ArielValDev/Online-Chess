from enum import Enum

FPS = 240
MOVE_TIME = 0.07
SNAP_RANGE = 50

PIECES_ICON_FOLDER = "Pieces"

"""DISPLAY"""
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 800

BOARD_SIZE = 800
PIECE_PREC_OF_SQUARE = 0.75
CIRCLE_PREC_OF_SQUARE = 1/6.7
ARROW_PREC_OF_SQUARE = 1/5 # 5.7
ARROW_POINT_PREC_OF_ARROW_RECT = 3.2 # 2.7

class MarkType:

    CIRCLE = "circle"
    RED_SQUARE = "red_square"
    YLW_SQUARE = "yellow_square"
    ARROW = "arrow"
    TARGET = "target"


class Colors:

    BLACK = (208, 139, 71)
    WHITE = (254, 206, 158)
    RED = (235, 97, 80, int(255 * 0.9))
    GRAY = (130, 130, 130, int(255 * 0.3))
    YELLOW = (248, 244, 132, int(255 * 0.65))
    ORANGE = (255, 196, 76, int(255 * 0.8))


class PieceKind(Enum):

    PAWN = "pawn"
    KNIGHT = "knight"
    BISHOP = "bishop"
    ROOK = "rook"
    QUEEN = "queen"
    KING = "king"


class PieceColor(Enum):

    WHITE = "white"
    BLACK = "black"


class Square:
    a1 = "a1"; a2 = "a2"; a3 = "a3"; a4 = "a4"; a5 = "a5"; a6 = "a6"; a7 = "a7"; a8 = "a8"
    b1 = "b1"; b2 = "b2"; b3 = "b3"; b4 = "b4"; b5 = "b5"; b6 = "b6"; b7 = "b7"; b8 = "b8"
    c1 = "c1"; c2 = "c2"; c3 = "c3"; c4 = "c4"; c5 = "c5"; c6 = "c6"; c7 = "c7"; c8 = "c8"
    d1 = "d1"; d2 = "d2"; d3 = "d3"; d4 = "d4"; d5 = "d5"; d6 = "d6"; d7 = "d7"; d8 = "d8"
    e1 = "e1"; e2 = "e2"; e3 = "e3"; e4 = "e4"; e5 = "e5"; e6 = "e6"; e7 = "e7"; e8 = "e8"
    f1 = "f1"; f2 = "f2"; f3 = "f3"; f4 = "f4"; f5 = "f5"; f6 = "f6"; f7 = "f7"; f8 = "f8"
    g1 = "g1"; g2 = "g2"; g3 = "g3"; g4 = "g4"; g5 = "g5"; g6 = "g6"; g7 = "g7"; g8 = "g8"
    h1 = "h1"; h2 = "h2"; h3 = "h3"; h4 = "h4"; h5 = "h5"; h6 = "h6"; h7 = "h7"; h8 = "h8"

class Direction:
    def __init__(self, repeating, directions):
        self.repeating = repeating
        self.directions = directions

DIRECTIONS = {
            PieceKind.ROOK: Direction(True, [(0, 1), (1, 0), (0, -1), (-1, 0)]),
            PieceKind.BISHOP: Direction(True, [(1, 1), (1, -1), (-1, 1), (-1, -1)]),
            PieceKind.QUEEN: Direction(True, [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]),
            PieceKind.KNIGHT: Direction(False, [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]),
            PieceKind.KING: Direction(False, [(1, 1), (1, 0), (1, -1), (0, 1), (0, -1), (-1, 1), (-1, 0), (-1, -1)])
        }

# ---CALCS--- #
BOARD_SIZE = BOARD_SIZE // 8 * 8
SQUARE_SIZE = BOARD_SIZE // 8
CIRCLE_SIZE = SQUARE_SIZE * CIRCLE_PREC_OF_SQUARE
ARROW_THICKNESS = SQUARE_SIZE * ARROW_PREC_OF_SQUARE
ARROW_POINT_WIDTH = ARROW_THICKNESS * ARROW_POINT_PREC_OF_ARROW_RECT
ARROW_POINT_HEIGHT = ARROW_POINT_WIDTH * 0.8


CIRCLE_IN_SQUARE_RADIUS = (SQUARE_SIZE // 2) - 15

