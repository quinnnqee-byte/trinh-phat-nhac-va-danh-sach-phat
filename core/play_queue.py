class _QueueNode:
    """Node nội bộ của hàng đợi để không ghi đè next/prev của Playlist Node."""
    def __init__(self, playlist_node):
        self.data = playlist_node
        self.next = None


class PlayQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def is_empty(self):
        return self.size == 0

    def enqueue(self, playlist_node):
        if playlist_node is None:
            return
        q_node = _QueueNode(playlist_node)
        if self.is_empty():
            self.front = q_node
            self.rear = q_node
        else:
            self.rear.next = q_node
            self.rear = q_node
        self.size += 1

    def dequeue(self):
        if self.is_empty():
            return None
        removed = self.front
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return removed.data

    def peek(self):
        return None if self.is_empty() else self.front.data

    def remove(self, playlist_node):
        """Xóa tất cả các tham chiếu đến `playlist_node` trong hàng đợi."""
        prev = None
        curr = self.front
        while curr is not None:
            if curr.data is playlist_node:
                if prev is None:
                    self.front = curr.next
                else:
                    prev.next = curr.next
                if curr is self.rear:
                    self.rear = prev
                self.size -= 1
                curr = curr.next if prev is None else prev.next
            else:
                prev = curr
                curr = curr.next

    def clear(self):
        self.front = None
        self.rear = None
        self.size = 0

    def to_list(self):
        result = []
        curr = self.front
        while curr is not None:
            result.append(curr.data)
            curr = curr.next
        return result
