import threading
import time

from board_manager import BoardManager
import socket
from Crypto.Cipher import PKCS1_OAEP, AES
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from player import Player
import utils
import pygame
import sys
from constants import *


SP = '\0'
PORT = 12345
IP = "127.0.0.1"
PAD = 8

screen_state = "menu"
lock = threading.Lock()

def log_message(direction: str, message):
    dir_label = "Received" if direction == "recv" else "sent"
    print(f"[+] {dir_label} message: {message}")

def encrypt_msg(data: bytes, key: bytes) -> bytes:
    iv = get_random_bytes(16)  # 16 bytes for AES block size
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(data, AES.block_size))
    return iv + ciphertext  # Prepend IV for decryption

def decrypt_msg(encrypted_data: bytes, key: bytes) -> bytes:
    iv = encrypted_data[:16]
    ciphertext = encrypted_data[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = unpad(cipher.decrypt(ciphertext), AES.block_size)
    return plaintext

def send_msg(player, method, *params):
    enc_msg = (SP + method + (SP + SP.join(params) if params else "")).encode()
    log_message("sent", enc_msg)
    enc_msg = enc_msg if not player.aes_key else encrypt_msg(enc_msg, player.aes_key)
    leng = str(len(enc_msg)).zfill(PAD).encode()
    fin_msg = leng + enc_msg
    player.sock.send(fin_msg)

def recv_msg(player):
    try:
        leng = player.sock.recv(PAD)
        if not leng:
            return None
        leng = int(leng.decode())
    except Exception as e:
        print(f"[ERROR] Receiving length failed: {e}")
        return None

    msg = b""
    while len(msg) < leng:
        try:
            data = player.sock.recv(leng - len(msg))
            if not data:return None
            msg += data
        except Exception as e:
            print(f"[ERROR] Receiving message failed: {e}")
            return None

    if player.aes_key:
        msg = decrypt_msg(msg, player.aes_key)
    msg = msg[1:].decode()   # Remove leading SP
    parts = msg.split(SP, 1)
    method = parts[0]
    params = parts[1].split(SP) if len(parts) > 1 else []
    result = {"method": method, "params": params}
    log_message("recv", result)
    return result

def init_aes(player):
    send_msg(player, "GPBK")
    response = recv_msg(player)
    if response is None: return
    if response["method"] != "PUBK":
        print("[ERROR] Expected PUBK response")
        return

    public_key_pem = response["params"][0].encode()
    public_key = RSA.import_key(public_key_pem)
    aes_key = get_random_bytes(32)
    cipher_rsa = PKCS1_OAEP.new(public_key)
    enc_aes_key = cipher_rsa.encrypt(aes_key)

    send_msg(player, "AESK", enc_aes_key.hex())
    player.aes_key = aes_key
    return True

def play_menu():
    global screen_state
    pygame.init()
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess By Ariel Val")

    # Load and scale background image
    bg_image = pygame.image.load("chess_bg.jpg")
    bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))

    # Fonts
    title_font = pygame.font.Font(None, 100)
    button_font = pygame.font.Font(None, 50)

    # Colors
    chess_green = (92, 174, 54)
    white = (255, 255, 255)
    transparent_black = (0, 0, 0, 150)

    # Title
    title_text = title_font.render("Chess By Ariel Val", True, chess_green)
    title_rect = title_text.get_rect(center=(WIDTH // 2, HEIGHT // 4))

    # Button setup
    button_width, button_height = 200, 70
    button_rect = pygame.Rect(
        (WIDTH - button_width) // 2,
        HEIGHT // 2,
        button_width,
        button_height
    )

    # Button surface with alpha for transparency
    button_surface = pygame.Surface((button_width, button_height), pygame.SRCALPHA)
    pygame.draw.rect(button_surface, transparent_black, button_surface.get_rect(), border_radius=25)

    # Button text
    button_text = button_font.render("Play", True, chess_green)
    text_rect = button_text.get_rect(center=button_rect.center)

    while screen_state == "menu":
        screen.blit(bg_image, (0, 0))
        screen.blit(title_text, title_rect)
        screen.blit(button_surface, button_rect.topleft)
        screen.blit(button_text, text_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(event.pos):
                    screen_state = "searching"  # Start game

        pygame.display.flip()

    return

def search_menu():
    pygame.init()
    WIDTH, HEIGHT = 800, 600
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Chess By Ariel Val - Searching")

    # Load and scale background image
    bg_image = pygame.image.load("chess_bg.jpg")
    bg_image = pygame.transform.scale(bg_image, (WIDTH, HEIGHT))

    # Fonts
    search_font = pygame.font.Font(None, 70)
    chess_green = (92, 174, 54)
    white = (255, 255, 255)

    base_text = "Searching for match"
    dot_count = 0
    dot_timer = 0
    dot_interval = 500  # milliseconds per dot change

    clock = pygame.time.Clock()
    while screen_state == "searching":
        dt = clock.tick(60)  # Limit to 60 FPS and get milliseconds elapsed

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # Update dot animation timer
        dot_timer += dt
        if dot_timer >= dot_interval:
            dot_timer = 0
            dot_count = (dot_count + 1) % 4  # cycles 0,1,2,3

        # Build the text with dots
        dots = '.' * dot_count
        display_text = base_text + dots

        # Render text
        text_surf = search_font.render(display_text, True, chess_green)
        text_rect = text_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2))

        # Draw everything
        screen.blit(bg_image, (0, 0))
        screen.blit(text_surf, text_rect)
        pygame.display.flip()

def menu(player):
    global screen_state
    match_params = []

    def wait_for_match():
        global screen_state
        nonlocal match_params
        while screen_state == "searching":
            msg = recv_msg(player)
            if msg is None:
                break  # Disconnected or error
            if msg["method"] == "MCHF":
                match_params = msg["params"]
                screen_state = "game"
                player.has_game = True
                break

    play_menu()
    send_msg(player, "PLAY")
    threading.Thread(target=wait_for_match, daemon=True).start()
    search_menu()

    return match_params

def handle_method(player, game, method, params):
    if method == "SPLM":
        if not params[0]: return
        moves = params[0].split(',')
        start_square = params[1]
        game.mark_moves(moves, start_square)

    elif method == "MOVE":
        is_checked, from_square, to_square = params
        is_checked = bool(is_checked)
        game.handle_eaten(to_square)
        piece = game.get_piece_at_square(from_square)
        if piece.kind.value == PieceKind.KING.value and abs(ord(from_square[0]) - ord(to_square[0])) == 2:
            castle(from_square, to_square, game)
        if piece.kind.value == PieceKind.PAWN.value and piece.color.value == PieceColor.WHITE.value:
            handle_promotion(game, piece, to_square)
        game.board.move_piece(piece, to_square)
        if piece.color.value == player.color.value:
            game.board.clear_marks()

    elif method == "CMOV":
        square = params[0]
        game.board.move_piece(game.get_piece_at_square(square), square)

    elif method == "CHMT":
        player.has_game = False
        result_type = params[0]
        winner_color = None
        if result_type != "stalemate" and result_type != "technical":
            winner_color = params[1]

        game.running = False
        game.queue.append(f"{result_type},{winner_color}")

def handle_promotion(game, piece, to_square):
    if piece.kind.value != PieceKind.PAWN.value: return
    last_rank = '8' if piece.color == PieceColor.WHITE else '1'
    if to_square[1] == last_rank:
        piece.kind = PieceKind.QUEEN
        piece.square = to_square
        game.board.handle_promotion_image(piece)

def castle(from_square, to_square, game):
    rank = from_square[1]
    if to_square[0] == 'g':  # Kingside castling
        rook_from = 'h' + rank
        rook_to = 'f' + rank
    elif to_square[0] == 'c':  # Queenside castling
        rook_from = 'a' + rank
        rook_to = 'd' + rank

    rook = game.get_piece_at_square(rook_from)
    game.board.move_piece(rook, rook_to)

def handle_recv_game(player, game):
    while player.has_game:
        msg = recv_msg(player)
        if msg is None: continue
        method = msg["method"]
        params = msg["params"]
        threading.Thread(target=handle_method, args=(player, game, method, params), daemon=True).start()
        time.sleep(0.1)

def play_again(player):
    global screen_state
    utils.flip = False
    screen_state = "menu"
    start_menu(player)

def start_menu(player):
    params = menu(player)
    opponent = params[0]
    player.color = PieceColor.WHITE if params[1] == "white" else PieceColor.BLACK
    if player.color == PieceColor.BLACK:utils.flip = True
    pygame.display.set_caption(f"Chess By Ariel Val - Game Against: {opponent}")
    game = BoardManager(player, player.color, send_msg, {"play again": play_again})
    threading.Thread(target=handle_recv_game, args=(player, game), daemon=True).start()
    game.game_loop()

def main():
    sock = socket.socket()
    sock.connect((IP, PORT))
    player = Player(sock, IP)
    while not init_aes(player): pass
    start_menu(player)

if __name__ == "__main__":
    main()