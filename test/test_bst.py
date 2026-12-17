import unittest
from models.song import Song
from algorithms.bst import BST, build_from_playlist
from algorithms.statistics import artist_durations, top_artists, artist_durations_from_playlist
from test.helpers_p2 import make_playlist, random_rows


class TestBST(unittest.TestCase):
    def test_empty(self):
        t = BST()
        self.assertEqual(t.height(), 0)
        self.assertEqual(t.inorder(), [])
        self.assertIsNone(t.find("x"))
        self.assertEqual(artist_durations(t), [])
        self.assertEqual(top_artists(t, 3), [])

    def test_single_node(self):
        t = BST(); t.insert(Song("a", "X", 10))
        self.assertEqual(t.height(), 1); self.assertEqual(len(t), 1)
        self.assertEqual(t.find("x").total_duration, 10)

    def test_same_artist_grouped_case_insensitive(self):
        t = BST()
        t.insert(Song("a", "Adele", 100)); t.insert(Song("b", "ADELE", 50))
        t.insert(Song("c", "adele", 25))
        self.assertEqual(len(t), 1); self.assertEqual(t.num_songs, 3)
        n = t.find("Adele")
        self.assertEqual(n.total_duration, 175); self.assertEqual(len(n.songs), 3)
        self.assertEqual(n.artist, "Adele")           # giữ tên của bài đầu tiên

    def test_same_song_object_not_counted_twice(self):
        t = BST(); s = Song("a", "X", 10)
        self.assertTrue(t.insert(s)); self.assertFalse(t.insert(s))
        self.assertEqual(t.find("X").total_duration, 10)

    def test_equal_but_distinct_songs_both_kept(self):
        t = BST(); t.insert(Song("a", "X", 10)); t.insert(Song("a", "X", 10))
        self.assertEqual(t.find("X").total_duration, 20)

    def test_skewed_tree_no_recursion_error(self):
        t = BST()
        for i in range(5000):
            t.insert(Song("s", "A%05d" % i, 1))
        self.assertEqual(t.height(), 5000)
        self.assertEqual(len(t.inorder()), 5000)
        self.assertIsNotNone(t.find("A04999"))

    def test_inorder_sorted_and_height_bound(self):
        pl = make_playlist(random_rows(3000, seed=3, n_artists=500))
        t = build_from_playlist(pl)
        keys = [n.key for n in t.inorder()]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(len(keys), len(set(keys)))
        self.assertLessEqual(t.height(), len(t))

    def test_totals_match_reference(self):
        pl = make_playlist(random_rows(2000, seed=11, n_artists=40))
        ref = {}
        for n in pl.to_array():
            k = n.song.artist.lower()
            ref[k] = ref.get(k, 0) + n.song.duration
        pairs = artist_durations_from_playlist(pl)
        self.assertEqual({a.lower(): d for a, d in pairs}, ref)
        self.assertEqual(sum(d for _, d in pairs), pl.total_duration())
        # dựng lại nhiều lần vẫn không cộng đôi
        self.assertEqual(artist_durations_from_playlist(pl), pairs)

    def test_top_artists(self):
        t = BST()
        for a, d in [("B", 5), ("A", 5), ("C", 9), ("D", 1)]:
            t.insert(Song("s", a, d))
        self.assertEqual(top_artists(t), [("C", 9), ("A", 5), ("B", 5), ("D", 1)])
        self.assertEqual(top_artists(t, 2), [("C", 9), ("A", 5)])
        self.assertEqual(top_artists(t, 0), [])
        with self.assertRaises(ValueError):
            top_artists(t, -1)


if __name__ == "__main__":
    unittest.main()
