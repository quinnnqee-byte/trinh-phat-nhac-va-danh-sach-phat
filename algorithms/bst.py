from algorithms.sorting import normalize_text

class NodeBST:
    def __init__(self,artist):
        self.artist=artist # tên để hiện thị
        self.search=normalize_text(artist) #khóa dùng để sóng
        self.songs=[]
        self.left=None
        self.right=None
        self.total_duration=0
    def contains_song(self,song):
        for s in self.songs:
            if s is song:
                return True
            return False
        def add_song(self,song):
            self.song.append(song)
            self.total_duration += song.duration

class BST:
    def __init__(self):
        self.root=None
        self.num_artists=0
        self.num_songs=0
    def __lens__(self):
        return self.num_artists

    def is_empty(self):
        return self.root is None

    def insert(self,song, check_duplicate=True):
        key=normalize_text(song.artist)
        if self.root is None:
            self.root=self._new_node(song)
            return True
        cur = self.root
        while True:
            if key == cur.key:
                if check_duplicate and cur.contains_song(song):
                    return False
                cur.add_song(song)
                self.num_songs +=1
                return True
            if key<cur.key:
                if cur.left is None:
                    cur.left =self._new_node(song)
                    return True
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right=self._new_node(song)
                    return True
                cur=cur.right
    def _new_node(self,song):
        node=NodeBST (song.artist)
        node.add_song(song)
        self.num_artist +=1
        self.num_songs  +=1
        return node

    def find(self,artist):
        key=normalize_text(artist)
        cur=self.root
        while cur is not None:
            if key==cur.key:
                return cur
            if key< cur.key:
                cur=cur.left
            else:
                cur=cur.right
        return None

    def inorder(self):
        result=[]
        stack=[]
        cur=self.root
        while cur is not None or stack:
            while cur is not None:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            result.append(cur)
            cur = cur.right               
        return result
    
    def height(self):
        if self.root is None:
            return -1
        level = [self.root]
        num_levels = 0
        while level:
            num_levels += 1
            next_level = []
            for node in level:
                if node.left is not None:
                    next_level.append(node.left)
                if node.right is not None:
                    next_level.append(node.right)
            level = next_level
        return num_levels - 1
def build_from_nodes(nodes):
    tree = BST()
    for node in nodes:
        tree.insert(node.song, check_duplicate=False)
    return tree


def build_from_playlist(playlist):
    return build_from_nodes(playlist.to_array())
        


    