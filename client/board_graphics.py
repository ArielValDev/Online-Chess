
import pygame

import utils
from piece import MovingPiece
from constants import *
from piece import Piece
from marker import Marker

class BoardGraphics:

    def __init__(self):
        self.screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE))
        self.arrow_layer = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)
        self.board_layer = pygame.Surface((BOARD_SIZE, BOARD_SIZE))
        self.marker_layer = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)
        self.piece_layer = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)
        self.pieces_group = pygame.sprite.Group()
        self.markers_group = pygame.sprite.Group()
        self.arrow_group = pygame.sprite.Group()
        self.clock = pygame.time.Clock()
        self.__moving_pieces: list[MovingPiece] = []
        self.dragging_piece = None

    def add_event(self, event: str, func):
        self.event_dict[event] = func

    @staticmethod
    def __rescale_piece_size_to_square(piece_img):
        square_size = BOARD_SIZE / 8
        wid, hei = piece_img.get_size()
        target_height = (square_size * PIECE_PREC_OF_SQUARE)
        target_width = (wid / hei) * target_height
        return pygame.transform.smoothscale(piece_img, (int(target_width), int(target_height)))

    def draw_board(self, color: PieceColor):
        for i in range(64):
            y = i // 8 * SQUARE_SIZE
            x = i % 8 * SQUARE_SIZE
            curr_clr = Colors.WHITE if (i + i // 8) % 2 == 0 else Colors.BLACK
            self.__draw_square(x, y, SQUARE_SIZE, curr_clr, self.board_layer)

        row1 = [PieceKind.ROOK, PieceKind.KNIGHT, PieceKind.BISHOP, PieceKind.QUEEN, PieceKind.KING, PieceKind.BISHOP, PieceKind.KNIGHT,  PieceKind.ROOK]
        row2 = [PieceKind.PAWN] * 8

        for color in PieceColor:
            square = Square.a1 if color == PieceColor.WHITE else Square.a8

            for piece in row1:
                p = Piece(piece, color, square)
                self.create_piece(p, square)
                square = chr(ord(square[0]) + 1) + ("1" if color == PieceColor.WHITE else "8")

            square = Square.a2 if color == PieceColor.WHITE else Square.a7
            for piece in row2:
                p = Piece(piece, color, square)
                self.create_piece(p, square)
                square = chr(ord(square[0]) + 1) + ("2" if color == PieceColor.WHITE else "7")

        self.pieces_group.draw(self.piece_layer)
        self.screen.blit(self.piece_layer, (0, 0))
        pygame.display.flip()

    def create_piece(self, piece: Piece, square: str):
        piece.image = BoardGraphics.__rescale_piece_size_to_square(piece.image)
        piece.rect = piece.image.get_rect()
        piece.rect.x, piece.rect.y = utils.get_topleft_xy_piece(piece, square)
        self.pieces_group.add(piece)

    def mark_square(self, mark_type: MarkType, square_start: str, square_end: str = None):
        m = Marker(mark_type, square_start, square_end)
        rect = m.rect
        if mark_type == MarkType.ARROW:
            for marker in self.arrow_group:
                if marker.square_start == square_start and marker.square_end == square_end:
                    self.arrow_group.remove(marker)
                    break
            else:
                self.arrow_group.add(m)

            # 🔧 Clear layer before redraw
            self.arrow_layer.fill((0, 0, 0, 0))
            self.arrow_group.draw(self.arrow_layer)

        else:
            if mark_type == MarkType.RED_SQUARE:
                for marker in self.markers_group:
                    if marker.square == square_start:
                        self.markers_group.remove(marker)
                        break
                else:
                    self.markers_group.add(m)
            else:
                self.markers_group.add(m)

            # 🔧 Clear layer before redraw
            self.marker_layer.fill((0, 0, 0, 0))
            self.markers_group.draw(self.marker_layer)

        self.screen.blit(self.board_layer, (0, 0))
        self.screen.blit(self.marker_layer, (0, 0))
        self.screen.blit(self.piece_layer, (0, 0))
        self.screen.blit(self.arrow_layer, (0, 0))
        pygame.display.update(rect)

    def __draw_square(self, x, y, size, color: Colors, layer, blit = True):
        rect = pygame.Rect(x, y, size, size)
        layer.fill(color, rect)
        if blit:
            self.screen.blit(layer, (0, 0))
        return rect

    def remove_piece(self, piece: Piece):
        self.pieces_group.remove(piece)
        pygame.display.flip()

    def move_piece(self, piece: Piece, square: str):
        target_x, target_y = utils.get_topleft_xy_piece(piece, square)
        target_pos = (target_x, target_y)
        speed = ((target_x - piece.rect.x) / (FPS * MOVE_TIME)), ((target_y - piece.rect.y) / (FPS * MOVE_TIME))
        self.__moving_pieces.append(MovingPiece(piece, target_pos, speed, self.screen))
        piece.square = square


    def __clean_rect(self, piece: Piece):
        self.screen.blit(self.board_layer, (0, 0))
        self.screen.blit(self.marker_layer, (0, 0))
        rect = piece.rect
        self.piece_layer.fill((0, 0, 0, 0), rect)
        self.screen.blit(self.piece_layer, (0, 0))
        self.screen.blit(self.arrow_layer, (0, 0))

    def mark_last_move(self, from_square: str, to_square: str):
        self.mark_square(MarkType.YLW_SQUARE, from_square)
        self.mark_square(MarkType.YLW_SQUARE, to_square)
        self.update_square(from_square)
        self.update_square(to_square)

    def update_square(self, square: str):
        x, y = utils.chess_coords_to_xy_coords(square)
        rect = pygame.Rect(x, y, SQUARE_SIZE, SQUARE_SIZE)
        pygame.display.update(rect)

    def clear_marks(self):
        self.markers_group.empty()
        self.arrow_group.empty()
        self.marker_layer.fill((0, 0, 0, 0))
        self.arrow_layer.fill((0, 0, 0, 0))
        self.screen.blit(self.board_layer, (0, 0))
        self.screen.blit(self.marker_layer, (0, 0))
        self.screen.blit(self.piece_layer, (0, 0))
        self.screen.blit(self.arrow_layer, (0, 0))
        pygame.display.flip()

    def drag_piece(self, piece):
        mouse_x, mouse_y = pygame.mouse.get_pos()
        piece.rect.center = (mouse_x, mouse_y)

        self.screen.blit(self.board_layer, (0, 0))
        self.screen.blit(self.marker_layer, (0, 0))
        self.piece_layer.fill((0, 0, 0, 0))
        self.pieces_group.draw(self.piece_layer)
        self.screen.blit(self.piece_layer, (0, 0))
        self.screen.blit(self.arrow_layer, (0, 0))

        self.screen.blit(piece.image, piece.rect)
        pygame.display.flip()

    def clean_square_piece(self, square):
        self.screen.blit(self.board_layer, (0, 0))
        self.screen.blit(self.marker_layer, (0, 0))
        self.piece_layer.fill((0, 0, 0, 0))
        self.pieces_group.draw(self.piece_layer)
        self.screen.blit(self.piece_layer, (0, 0))
        self.screen.blit(self.arrow_layer, (0, 0))
        self.update_square(square)

    def handle_promotion_image(self, piece):
        self.remove_piece(piece)
        promoted_piece = Piece(PieceKind.QUEEN, piece.color, piece.square)
        self.create_piece(promoted_piece, piece.square)
        self.pieces_group.draw(self.piece_layer)
        self.screen.blit(self.piece_layer, (0, 0))
        pygame.display.flip()

    def tick(self):
        if self.dragging_piece:
            self.drag_piece(self.dragging_piece)
        for moving_piece in self.__moving_pieces:
            self.__clean_rect(moving_piece.piece)
            prev_rect = moving_piece.piece.rect.copy()
            if moving_piece.update():
                self.__moving_pieces.remove(moving_piece)
                if moving_piece.from_square != moving_piece.piece.square:
                    self.mark_last_move(moving_piece.from_square, moving_piece.piece.square)
            self.pieces_group.draw(self.piece_layer)

            self.screen.blit(self.board_layer, (0, 0))
            self.screen.blit(self.marker_layer, (0, 0))
            self.screen.blit(self.piece_layer, (0, 0))
            self.screen.blit(self.arrow_layer, (0, 0))

            pygame.display.flip()
            # pygame.display.update(moving_piece.piece.rect)
            # pygame.display.update(prev_rect)
        self.clock.tick(FPS)
