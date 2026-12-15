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


from core.player import Player


class IntegratedPlayer(Player):
    """Bổ sung quy tắc không quay lại bài đã xóa, không sửa module nhóm."""
    def remove_song(self, node):
        if not any(n is node for n in self.playlist.to_array()):
            return None
        removed = super().remove_song(node)
        if removed is not None:
            self.history.remove(removed)
        return removed

    def next(self, auto=False):
        old = self.playing
        result = super().next(auto=auto)
        if old is not None and old.next is None:
            self.history.remove(old)
        return result
