import pygame
import math
from constants import *

class Piece(pygame.sprite.Sprite):

    def __init__(self, kind: PieceKind, color: PieceColor, square: str):
        super().__init__()
        self.kind = kind
        self.color = color
        self.path = f"{PIECES_ICON_FOLDER}/{color.value}-{kind.value}.png"
        self.image = pygame.image.load(self.path)
        self.rect = self.image.get_rect()
        self.square: str = square

class MovingPiece:
    def __init__(self, piece: Piece, target_pos: tuple, speed: tuple, screen):
            self.piece = piece
            self.target_pos = target_pos
            self.speed = speed
            self.screen = screen
            self.from_square = piece.square

    def update(self):
        dist = math.sqrt(pow(self.piece.rect.x - self.target_pos[0], 2) + pow(self.piece.rect.y - self.target_pos[1], 2))
        if dist <= SNAP_RANGE:
            self.piece.rect.x = self.target_pos[0]
            self.piece.rect.y = self.target_pos[1]
            return True
        else:
            self.piece.rect.x += self.speed[0]
            self.piece.rect.y += self.speed[1]