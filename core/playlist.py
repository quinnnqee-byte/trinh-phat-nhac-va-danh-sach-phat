import sys
from models.node import Node


class Playlist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self): 
        return self.size == 0

    def add_song(self, song, after=None):
        """Thêm bài hát vào cuối hoặc chèn ngay sau Node `after`."""
        new_node = Node(song)

        if self.is_empty():
            new_node.next = new_node
            new_node.prev = new_node
            self.head = new_node
            self.tail = new_node
            self.size = 1
            return new_node

        if after is None or after is self.tail:
            # Thêm vào cuối
            new_node.prev = self.tail
            new_node.next = self.head
            self.tail.next = new_node
            self.head.prev = new_node
            self.tail = new_node
        else:
            # Thêm sau Node `after`
            next_node = after.next
            after.next = new_node
            new_node.prev = after
            new_node.next = next_node
            next_node.prev = new_node

        self.size += 1
        return new_node

    def remove_song(self, node):
        """Xóa một Node khỏi danh sách đôi vòng."""
        if self.is_empty() or node is None:
            return None

        if self.size == 1:
            if self.head is not node:
                return None
            self.head = None
            self.tail = None
            self.size = 0
        else:
            node.prev.next = node.next
            node.next.prev = node.prev
            if node is self.head:
                self.head = node.next
            if node is self.tail:
                self.tail = node.prev
            self.size -= 1

        node.next = None
        node.prev = None
        return node

    def merge(self, other):
        """Gộp Playlist `other` vào cuối Playlist hiện tại."""
        if other is None or other.is_empty():
            return self

        if self.is_empty():
            self.head = other.head
            self.tail = other.tail
            self.size = other.size
        else:
            self.tail.next = other.head
            other.head.prev = self.tail
            other.tail.next = self.head
            self.head.prev = other.tail
            self.tail = other.tail
            self.size += other.size

        # Làm rỗng danh sách `other` để tránh xung đột con trỏ
        other.head = None
        other.tail = None
        other.size = 0
        return self

    def to_array(self):
        """Trả về mảng chứa chính các Node cũ."""
        arr = []
        if self.is_empty():
            return arr
        curr = self.head
        for _ in range(self.size):
            arr.append(curr)
            curr = curr.next
        return arr

    def from_array(self, arr):
        """Dựng lại danh sách đôi vòng từ mảng Node cũ (không tạo Node mới)."""
        n = len(arr)
        if n == 0:
            self.head = None
            self.tail = None
            self.size = 0
            return

        self.head = arr[0]
        self.tail = arr[-1]
        self.size = n

        for i in range(n):
            arr[i].next = arr[(i + 1) % n]
            arr[i].prev = arr[(i - 1) % n]

    def break_circle(self):
        """Mở vòng để phục vụ Merge Sort."""
        if not self.is_empty():
            self.head.prev = None
            self.tail.next = None

    def close_circle(self):
        """Đóng vòng trở lại sau khi sắp xếp."""
        if not self.is_empty():
            self.head.prev = self.tail
            self.tail.next = self.head

    def _total_duration_recursive(self, node, remaining):
        if remaining == 0 or node is None:
            return 0
        return node.song.duration + self._total_duration_recursive(node.next, remaining - 1)

    def total_duration(self):
        """Tính tổng thời lượng bằng đệ quy theo yêu cầu Chủ đề 10."""
        if self.is_empty():
            return 0
        if self.size + 50 > sys.getrecursionlimit():
            sys.setrecursionlimit(self.size + 50)
        return self._total_duration_recursive(self.head, self.size)
