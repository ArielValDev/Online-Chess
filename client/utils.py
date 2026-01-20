from constants import *
from piece import Piece
import pygame
flip = False
def chess_coords_to_xy_coords(square: str):
    x = (ord(square[0]) - 97) * (BOARD_SIZE / 8)
    y = BOARD_SIZE - int(square[1]) * (BOARD_SIZE / 8)
    if flip:
        x = BOARD_SIZE - SQUARE_SIZE - x
        y = BOARD_SIZE - SQUARE_SIZE - y
    return int(x), int(y)

def get_center_of_square(square: str):
    x, y = chess_coords_to_xy_coords(square)
    return (x + SQUARE_SIZE // 2), (y + SQUARE_SIZE // 2)

def xy_pos_to_square(x, y):
    if x < 0 or x > BOARD_SIZE or y < 0 or y > BOARD_SIZE: return None
    if flip:
        x = BOARD_SIZE - x
        y = BOARD_SIZE - y
    col = chr(x // (BOARD_SIZE // 8) + 97)
    row = str(8 - y // (BOARD_SIZE // 8))
    return col + row

def get_topleft_xy_piece(piece: Piece, square: str):
    center_x, center_y = get_center_of_square(square)
    return center_x - (piece.image.get_size()[0] // 2), center_y - (piece.image.get_size()[1] // 2)



