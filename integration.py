"""Lớp nối giữa Player và các hàm trong algorithms/ (khác tên tham số)."""
from algorithms.shuffle import shuffle_playlist


def shuffle_adapter(playlist, current_node=None, seed=None):
    """Player.shuffle gọi shuffle_func(playlist, current_node=..., seed=...) nhưng
    shuffle_playlist đặt tên tham số là `playing`. Hàm này dịch giữa hai bên, và bỏ qua
    bài đang phát nếu nó đã bị xóa khỏi playlist (next == None) để khỏi ném ValueError."""
    playing = current_node
    if playing is not None and playing.next is None:
        playing = None
    return shuffle_playlist(playlist, playing=playing, seed=seed)
