from core.play_queue import PlayQueue
from core.history import History


class Player:
    REPEAT_OFF = "OFF"
    REPEAT_ALL = "ALL"
    REPEAT_ONE = "ONE"

    def __init__(self, playlist):
        self.playlist = playlist
        self.playing = playlist.head if not playlist.is_empty() else None
        self.context_pos = self.playing
        self.queue = PlayQueue()
        self.history = History()
        self.repeat_mode = self.REPEAT_OFF
        self._context_shifted = False  # Đánh dấu context_pos vừa dời do xóa bài

    def set_repeat(self, mode):
        if mode not in (self.REPEAT_OFF, self.REPEAT_ALL, self.REPEAT_ONE):
            raise ValueError("Chế độ lặp không hợp lệ.")
        self.repeat_mode = mode

    def cycle_repeat(self):
        """Quay vòng: OFF -> ALL -> ONE -> OFF."""
        if self.repeat_mode == self.REPEAT_OFF:
            self.repeat_mode = self.REPEAT_ALL
        elif self.repeat_mode == self.REPEAT_ALL:
            self.repeat_mode = self.REPEAT_ONE
        else:
            self.repeat_mode = self.REPEAT_OFF
        return self.repeat_mode

    def add_to_queue(self, node):
        """Thêm bài đã có trong Playlist vào cuối hàng đợi (cho phép trùng)."""
        if node is not None:
            self.queue.enqueue(node)

    def add_song(self, song, after_current=True):
        """Mặc định chèn bài mới ngay sau bài đang phát trong O(1)."""
        target = None
        if after_current:
            # Nếu playing vẫn còn trong playlist (next != None) thì chèn sau playing
            if self.playing is not None and self.playing.next is not None:
                target = self.playing
            elif self.context_pos is not None:
                target = self.context_pos

        new_node = self.playlist.add_song(song, after=target)
        if self.playing is None:
            self.playing = new_node
            self.context_pos = new_node
            self._context_shifted = False
        return new_node

    def remove_song(self, node):
        """Xóa bài theo đúng quy tắc Mục 7 trong giả định thiết kế."""
        if node is None or self.playlist.is_empty():
            return None

        # Xóa mọi lần xuất hiện của bài này trong hàng đợi
        self.queue.remove(node)

        # Trường hợp bài duy nhất còn lại trong danh sách
        if self.playlist.size == 1 and self.playlist.head is node:
            self.playing = None
            self.context_pos = None
            self._context_shifted = False
            return self.playlist.remove_song(node)

        # Nếu bài bị xóa trùng với context_pos -> dời sang bài kế tiếp trước khi xóa
        if self.context_pos is node:
            self.context_pos = node.next
            self._context_shifted = True

        # Lưu ý: Nếu node là self.playing, giữ nguyên self.playing cho tới khi chuyển bài
        return self.playlist.remove_song(node)

    def next(self, auto=False):
        """
        Chuyển bài tiếp theo.
        - auto=True: bài tự kết thúc (REPEAT_ONE sẽ phát lại bài hiện tại).
        - auto=False: người dùng bấm 'Sau' (vẫn chuyển sang bài kế tiếp kể cả khi REPEAT_ONE).
        """
        if self.playlist.is_empty():
            self.playing = None
            self.context_pos = None
            return None

        # Chỉ lặp lại bài hiện tại khi bài tự kết thúc
        if auto and self.repeat_mode == self.REPEAT_ONE and self.playing is not None:
            return self.playing

        # Lưu bài vừa phát vào ngăn xếp lịch sử
        if self.playing is not None:
            self.history.push(self.playing)

        # 1. Ưu tiên lấy bài từ hàng đợi "phát tiếp" (FIFO)
        if not self.queue.is_empty():
            self.playing = self.queue.dequeue()
            return self.playing

        # 2. Hàng đợi rỗng -> đi tiếp trên danh sách vòng theo context_pos
        if self.context_pos is None:
            self.context_pos = self.playlist.head
            self.playing = self.context_pos
            self._context_shifted = False
            return self.playing

        # Nếu context_pos vừa được dời sang bài kế tiếp do xóa bài cũ -> phát ngay bài đó
        if self._context_shifted:
            self.playing = self.context_pos
            self._context_shifted = False
            return self.playing

        # Hết bài cuối ở chế độ OFF -> dừng
        if self.repeat_mode == self.REPEAT_OFF and self.context_pos is self.playlist.tail:
            self.playing = None
            return None

        self.context_pos = self.context_pos.next
        self.playing = self.context_pos
        return self.playing

    def previous(self):
        """Quay lại bài vừa nghe theo lịch sử. Nếu rỗng thì không làm gì và trả về None."""
        if self.history.is_empty():
            return None

        prev_node = self.history.pop()
        self.playing = prev_node
        return self.playing

    def shuffle(self, shuffle_func, seed=None):
        """Xáo trộn giữ bài đang phát ở đầu danh sách, giữ nguyên queue và history."""
        if self.playlist.size <= 1:
            return
        shuffle_func(self.playlist, current_node=self.playing, seed=seed)

    def sort(self, sort_func, criterion="name"):
        """Sắp xếp không làm gián đoạn playing, giữ nguyên context_pos, queue và history."""
        if self.playlist.size <= 1:
            return
        sort_func(self.playlist, criterion)
