import random
from models.song import Song
from core.playlist import Playlist


def make_playlist(rows):
    pl = Playlist()
    for name, artist, duration in rows:
        pl.add_song(Song(name, artist, duration))
    return pl


def random_rows(n, seed=1, n_names=30, n_artists=15, max_dur=12):
    """Dữ liệu cố ý trùng tên / nghệ sĩ / thời lượng."""
    r = random.Random(seed)
    return [("Song%d" % r.randint(1, n_names),
             "Artist%d" % r.randint(1, n_artists),
             r.randint(1, max_dur)) for _ in range(n)]


def names(pl):
    return [n.song.name for n in pl.to_array()]


def assert_circular_ok(tc, pl):
    """Kiểm tra liên kết hai chiều + vòng + size."""
    if pl.head is None:
        tc.assertIsNone(pl.tail); tc.assertEqual(pl.size, 0); return
    tc.assertIs(pl.head.prev, pl.tail)
    tc.assertIs(pl.tail.next, pl.head)
    node, count = pl.head, 0
    while True:
        tc.assertIs(node.next.prev, node)
        node = node.next; count += 1
        if node is pl.head:
            break
        tc.assertLessEqual(count, pl.size)
    tc.assertEqual(count, pl.size)