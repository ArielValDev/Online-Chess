import time

import pygame
import board_graphics
from constants import MarkType, PieceKind, PieceColor, DIRECTIONS
from piece import Piece
import utils
import sys

class BoardManager:
    def __init__(self, player, color: PieceColor, send_msg, callbacks):
        self.board = board_graphics.BoardGraphics()
        self.drag_squares = [None, None]
        self.color = color
        self.is_checked = False
        self.debug_mode = False
        self.running = True
        self.player = player
        self.send_msg = send_msg
        self.clicked_piece = None
        self.result_to_show = (None, None)
        self.queue = []
        self.callbacks = callbacks

    def show_game_over_screen(self, result_type: str, winner_color: str = None):
        WIDTH, HEIGHT = self.board.screen.get_size()
        pygame.display.set_caption("Game Over")

        # Load background
        bg_image = pygame.image.load("chess_bg.jpg")
        bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))

        # Fonts
        title_font = pygame.font.Font(None, 80)
        button_font = pygame.font.Font(None, 50)

        # Colors
        chess_green = (92, 174, 54)
        red = (200, 50, 50)
        white = (255, 255, 255)
        transparent_black = (0, 0, 0, 180)

        if result_type == 'checkmate' and winner_color:
            message = f"{winner_color} Wins by Checkmate!"
        elif result_type == 'stalemate':
            message = "Draw by Stalemate!"
        elif result_type == "technical":
            message = f"Technical win"
        else:
            message = "Game Over!"

        title_surf = title_font.render(message, True, chess_green)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 4))

        button_w, button_h = 220, 70
        spacing = 40
        play_again_rect = pygame.Rect((WIDTH - button_w) // 2, HEIGHT // 2, button_w, button_h)
        exit_rect = pygame.Rect((WIDTH - button_w) // 2, HEIGHT // 2 + button_h + spacing, button_w, button_h)

        button_surf = pygame.Surface((button_w, button_h), pygame.SRCALPHA)
        pygame.draw.rect(button_surf, transparent_black, button_surf.get_rect(), border_radius=20)

        clock = pygame.time.Clock()

        while True:
            self.board.screen.blit(bg_image, (0, 0))
            self.board.screen.blit(title_surf, title_rect)

            self.board.screen.blit(button_surf, play_again_rect.topleft)
            self.board.screen.blit(button_surf, exit_rect.topleft)

            play_text = button_font.render("Play Again", True, white)
            exit_text = button_font.render("Exit", True, red)

            self.board.screen.blit(play_text, play_text.get_rect(center=play_again_rect.center))
            self.board.screen.blit(exit_text, exit_text.get_rect(center=exit_rect.center))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if play_again_rect.collidepoint(event.pos):
                        return "play_again"
                    elif exit_rect.collidepoint(event.pos):
                        pygame.quit()
                        sys.exit()

            pygame.display.flip()
            clock.tick(60)

    def game_loop(self):
        pygame.init()
        self.board.draw_board(self.color)
        while self.running:
            self.__handle_events(pygame.event.get())
            self.board.tick()
            if not self.queue: continue
            curr_action = self.queue.pop()
            if curr_action in self.callbacks:
                self.callbacks[curr_action](self.player)
            else:
                result_type, winner_color = curr_action.split(',')
                action = self.show_game_over_screen(result_type, winner_color)
                if action == "play_again":
                    self.queue.append("play again")
                    self.running = True
                else:
                    pygame.quit()
                    sys.exit()

    def __handle_events(self, events):
        x, y = pygame.mouse.get_pos()
        square = utils.xy_pos_to_square(x, y)
        piece = self.get_piece_at_square(square)

        for event in events:
            if event.type == pygame.QUIT: self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN: self.__handle_mouse_down(event, square, piece)
            elif event.type == pygame.MOUSEBUTTONUP: self.__handle_mouse_up(event, square, piece)

    def __handle_mouse_down(self, event, square, piece):
        if not pygame.mouse.get_pressed()[0]:  # not Left-click
            self.clicked_piece = None
            self.drag_squares[0] = square
            return
        can_move_piece = piece and (piece.color.value == self.color.value or self.debug_mode)

        if self.clicked_piece:
            self.send_msg(self.player, "MOVE", self.clicked_piece.square, square)

        self.board.clear_marks()
        if can_move_piece:
            self.send_msg(self.player, "GPLM", piece.square)
        self.__handle_dragging(True, square, piece)

    def __handle_mouse_up(self, event, square, piece):
        if event.button == 1:  # Left click
            self.__handle_dragging(False, square)
            return

        self.drag_squares[1] = square
        if self.drag_squares[1] and self.drag_squares[0]:
            unflip = False
            if utils.flip:
                utils.flip=False
                unflip = True
                self.drag_squares[0], self.drag_squares[1] = self.flip_square(self.drag_squares[0]), self.flip_square(self.drag_squares[1])

            self.__mark(self.drag_squares[0], self.drag_squares[1])
            if unflip: utils.flip = True

    def flip_square(self, square):
        file = square[0]
        rank = square[1]
        flipped_file = chr(ord('h') - (ord(file) - ord('a')))
        flipped_rank = str(9 - int(rank))
        return flipped_file + flipped_rank

    def __mark(self, start_square, end_square):
        mark_type = MarkType.RED_SQUARE if start_square == end_square else MarkType.ARROW
        self.board.mark_square(mark_type, start_square, end_square)

    def mark_moves(self, moves, start_square):
        piece = self.get_piece_at_square(start_square)
        for move in moves:
            target = self.get_piece_at_square(move)
            mark_type = MarkType.TARGET if target and target.color != piece.color else MarkType.CIRCLE
            self.board.mark_square(mark_type, move)

    def __handle_dragging(self, drag: bool, square: str, piece: Piece = None):
        if drag and piece:
            self.board.dragging_piece = piece
            return

        self.clicked_piece = None
        piece = self.board.dragging_piece
        self.board.dragging_piece = None
        if not piece: return
        if not square:
            self.board.move_piece(piece, piece.square)
            return

        self.send_msg(self.player, "MOVE", piece.square, square)
        self.clicked_piece = piece

    def handle_eaten(self, square):
        eaten_piece = self.get_piece_at_square(square)
        self.board.pieces_group.remove(eaten_piece)
        self.board.clean_square_piece(square)

    def get_piece_at_square(self, square: str):
        for piece in self.board.pieces_group:
            if piece.square == square:
                return piece
        return None
