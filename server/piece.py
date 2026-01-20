import pygame
from constants import *

class Piece:
    def __init__(self, kind: PieceKind, color: PieceColor, square: str):
        super().__init__()
        self.kind = kind
        self.color = color
        self.square: str = square
        if self.kind == PieceKind.KING or PieceKind.ROOK:
            self.moved = False

    def __eq__(self, other):
        if not isinstance(other, Piece):
            raise NotImplemented
        return (
            self.kind == other.kind and
            self.color == other.color and
            self.square == other.square
        )