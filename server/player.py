class Player:
    def __init__(self, socket, addr):
        self.sock = socket
        self.addr = addr
        self.color = None
        self.game_id = None
        self.aes_key = None
