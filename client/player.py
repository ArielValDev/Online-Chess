class Player:
    def __init__(self, socket, addr):
        self.sock = socket
        self.addr = addr
        self.color = None
        self.has_game = False
        self.aes_key = None
