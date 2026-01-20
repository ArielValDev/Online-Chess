import socket
import threading

from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad

from board_manager import BoardManager
from player import Player
from game import Game
import time
from constants import *
from piece import Piece

"""
---------------------Protocol---------------------
PUBK --> to client --> public key --> sending public key
GPBK --> from client | request --> get public key
PLAY --> from client | request --> start chess game
SRCH --> to client --> searching for players
MCHF --> to client --> match found
GPLM --> from client --> get piece legal moves
SPLM --> to client --> sent piece legal moves
MOVE --> from client --> ask to move piece --> might accept might not (the server)
MOVE --> to client --> enables to move piece --> client moves the piece
CMOV --> to client --> dont move the piece
CHMT --> to client --> checkmate occurred
---------------------Protocol---------------------
"""

class Server:
    def __init__(self, host="0.0.0.0", port=PORT):
        self.host = host
        self.port = port
        self.players = []
        self.games = []
        self.queue = []
        self.lock = threading.Lock()
        self.sock = socket.socket()

    def encrypt_msg(self, data: bytes, key: bytes) -> bytes:
        iv = get_random_bytes(16)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        ciphertext = cipher.encrypt(pad(data, AES.block_size))
        return iv + ciphertext

    def decrypt_msg(self, encrypted_data: bytes, key: bytes) -> bytes:
        iv = encrypted_data[:16]
        ciphertext = encrypted_data[16:]
        cipher = AES.new(key, AES.MODE_CBC, iv)
        return unpad(cipher.decrypt(ciphertext), AES.block_size)

    def generate_rsa_keys(self):
        key = RSA.generate(2048)
        private_key = key.export_key()
        public_key = key.publickey().export_key()
        return private_key, public_key

    def rsa_decrypt(self, encrypted_data, private_key):
        key = RSA.import_key(private_key)
        cipher_rsa = PKCS1_OAEP.new(key)
        return cipher_rsa.decrypt(encrypted_data)

    def exchange_keys(self, player, private_key, public_key):
        self.send_msg(player, "PUBK", public_key.decode())
        msg = self.recv_msg(player)
        if msg["method"] == "AESK":
            encrypted_key = bytes.fromhex(msg["params"][0])
            aes_key = self.rsa_decrypt(encrypted_key, private_key)
            print(f"[+] AES key exchanged successfully: {aes_key.hex()}")
            return aes_key
        else:
            print("[+] ERROR AES key exchange failed: didn't get 'AESK'")
            return None

    def rsa_to_aes(self, player):
        msg = {"method": ""}
        while msg["method"] != "GPBK":
            msg = self.recv_msg(player)
            if not msg:
                player.sock.close()
                return
        private_key, public_key = self.generate_rsa_keys()
        return self.exchange_keys(player, private_key, public_key)

    def log_message(self, direction: str, message, addr=None):
        dir_label = "Received" if direction == "recv" else "sent"
        prefix = f"[{addr}] " if addr else ""
        print(f"[+] {prefix}{dir_label} message: {message}")

    def send_msg(self, player, method, *params):
        enc_msg = (SP + method + (SP + SP.join(params) if params else "")).encode()
        self.log_message("sent", enc_msg, player.addr)
        enc_msg = enc_msg if not player.aes_key else self.encrypt_msg(enc_msg, player.aes_key)
        leng = str(len(enc_msg)).zfill(PAD).encode()

        fin_msg = leng + enc_msg
        player.sock.send(fin_msg)

    def recv_msg(self, player):
        try:
            leng = player.sock.recv(PAD)
            if not leng:
                return None
            leng = int(leng.decode())
        except Exception as e:
            self.handle_player_left(player)
            print(f"[ERROR] Receiving length failed: {e}")
            return None

        msg = b""
        while len(msg) < leng:
            try:
                data = player.sock.recv(leng - len(msg))
                if not data:
                    return None
                msg += data
            except Exception as e:
                self.handle_player_left(player)
                print(f"[ERROR] Receiving message failed for {player.addr}: {e}")
                return None

        if player.aes_key:
            msg = self.decrypt_msg(msg, player.aes_key)
        msg = msg[1:].decode()
        parts = msg.split(SP, 1)
        method = parts[0]
        params = parts[1].split(SP) if len(parts) > 1 else []
        result = {"method": method, "params": params}
        self.log_message("recv", result, player.addr)
        return result

    def handle_player_left(self, player):
        game = self.get_game_by_player(player)
        if not game: return
        opponent = game.player2 if player != game.player2 else game.player1
        self.send_msg(opponent, "CHMT", "technical")
        player.game_id = None
        opponent.game_id = None
        self.games.remove(game)

    def get_player(self, cli_sock, cli_addr):
        player = list(filter(lambda p: p.addr == cli_addr, self.players))
        if not player:
            player = Player(cli_sock, cli_addr)
            self.players.append(player)
        else:
            player = player[0]
        return player

    def match_players(self):
        while True:
            with self.lock:
                if len(self.queue) >= 2:
                    p1 = self.queue.pop(0)
                    p2 = self.queue.pop(0)
                    new_game = Game(p1, p2)
                    p1.game_id = new_game.game_id
                    p2.game_id = new_game.game_id
                    self.games.append(new_game)
                    self.send_msg(p1, "MCHF", f"{p2.addr[0]}:{p2.addr[1]}", p1.color.value)
                    self.send_msg(p2, "MCHF", f"{p1.addr[0]}:{p1.addr[1]}", p2.color.value)
                    print(f"[MATCH] Game {new_game.game_id} started between {p1.addr} and {p2.addr}")
            time.sleep(0.01)

    def get_game_by_player(self, player) -> Game:
        if not self.games: return None
        return next(g for g in self.games if g.game_id == player.game_id)

    def handle_method(self, player, method, params):
        if method == "PLAY":
            self.queue.append(player)
            self.send_msg(player, "SRCH")
            # Another thread is matching the players

        if player in self.players and method == "GPLM" and self.get_game_by_player(player):
            game = self.get_game_by_player(player)
            square = params[0]
            legal_moves = game.get_piece_legal_moves(player, square)
            self.send_msg(player, "SPLM", ','.join(legal_moves), square)

        if player in self.players and method == "MOVE" and self.get_game_by_player(player):
            game = self.get_game_by_player(player)
            can_move, is_checked, is_checkmated = game.move_request(player, params)
            if can_move:
                game.turn = game.player2 if player != game.player2 else game.player1
                from_square, to_square = params[0], params[1]
                self.send_msg(player, "MOVE", '1' if is_checked else '0', from_square, to_square)
                self.send_msg(game.player2 if player != game.player2 else game.player1, "MOVE", '1' if is_checked else '0', from_square, to_square)
            else:
                self.send_msg(player, "CMOV", params[0])

            if is_checkmated and not is_checked:
                opponent = game.player2 if player != game.player2 else game.player1
                time.sleep(1)
                self.send_msg(player, "CHMT", "stalemate")
                self.send_msg(opponent, "CHMT", "stalemate")
                player.game_id = None
                opponent.game_id = None
                self.games.remove(game)

            if is_checkmated and is_checked:
                opponent = game.player2 if player != game.player2 else game.player1
                time.sleep(1)
                self.send_msg(player, "CHMT", "checkmate", player.color.value)
                self.send_msg(opponent, "CHMT", "checkmate", player.color.value)
                player.game_id = None
                opponent.game_id = None
                self.games.remove(game)

    def handle_client(self, cli_sock, cli_addr):
        print(f"[+] New client connected: {cli_addr}")
        player = self.get_player(cli_sock, cli_addr)
        player.aes_key = self.rsa_to_aes(player)
        while True:
            msg = self.recv_msg(player)
            if not msg:
                if player in self.queue: self.queue.remove(player)
                player.sock.close()
                print(f"Client {player.addr} disconnected")
                break
            self.handle_method(player, msg["method"], msg["params"])

    def start(self):
        self.sock.bind((self.host, self.port))
        self.sock.listen(LISTEN)
        print(f"[SERVER] Listening on {self.host}:{self.port}")
        threads = []
        try:
            threading.Thread(target=self.match_players).start()
            while True:
                cli_sock, cli_addr = self.sock.accept()
                thread = threading.Thread(target=self.handle_client, args=(cli_sock, cli_addr))
                thread.start()
                threads.append(thread)
        except KeyboardInterrupt:
            print("\n[SERVER] Shutting down εїз")
        finally:
            self.sock.close()
            for thread in threads:
                thread.join()
            print("[SERVER] All client threads have finished. Goodbye! εїз")

if __name__ == "__main__":
    Server().start()
