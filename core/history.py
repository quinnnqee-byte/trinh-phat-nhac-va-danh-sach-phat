class _StackNode:
    def __init__(self, playlist_node):
        self.data = playlist_node
        self.next = None


class History:
    def __init__(self):
        self.top = None
        self.size = 0

    def is_empty(self):
        return self.size == 0

    def push(self, playlist_node):
        if playlist_node is None:
            return
        s_node = _StackNode(playlist_node)
        s_node.next = self.top
        self.top = s_node
        self.size += 1

    def pop(self):
        if self.is_empty():
            return None
        removed = self.top
        self.top = self.top.next
        self.size -= 1
        return removed.data

    def peek(self):
        return None if self.is_empty() else self.top.data

    def remove(self, playlist_node):
        """Loại bỏ bài hát khỏi lịch sử nếu bài hát bị xóa khỏi Playlist."""
        prev = None
        curr = self.top
        while curr is not None:
            if curr.data is playlist_node:
                if prev is None:
                    self.top = curr.next
                else:
                    prev.next = curr.next
                self.size -= 1
                curr = curr.next if prev is None else prev.next
            else:
                prev = curr
                curr = curr.next

    def get_history(self):
        """Trả về danh sách lịch sử từ gần nhất đến cũ nhất."""
        result = []
        curr = self.top
        while curr is not None:
            result.append(curr.data)
            curr = curr.next
        return result
