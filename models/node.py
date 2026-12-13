class Node:
    def __init__(self, song):
        self.song = song
        self.next = None
        self.prev = None

    def __repr__(self):
        return f"Node({self.song.name})"
