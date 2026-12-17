import unittest
from algorithms.searching import linear_search
from test.helpers_p2 import make_playlist


class TestSearching(unittest.TestCase):
    def test_empty_playlist(self):
        self.assertEqual(linear_search(make_playlist([]), "a"), [])

    def test_not_found(self):
        self.assertEqual(linear_search(make_playlist([("A", "X", 1)]), "zzz"), [])

    def test_multiple_matches_in_order(self):
        pl = make_playlist([("Love me", "X", 1), ("Other", "Y", 2), ("LOVE you", "Z", 3), ("Love me", "W", 4)])
        res = linear_search(pl, "love")
        self.assertEqual([n.song.artist for n in res], ["X", "Z", "W"])

    def test_exact(self):
        pl = make_playlist([("Love", "X", 1), ("Love me", "Y", 1)])
        self.assertEqual(len(linear_search(pl, "love", exact=True)), 1)

    def test_blank_keyword(self):
        self.assertEqual(linear_search(make_playlist([("A", "X", 1)]), "  "), [])

    def test_single_song_circle_terminates(self):
        self.assertEqual(len(linear_search(make_playlist([("A", "X", 1)]), "a")), 1)


if __name__ == "__main__":
    unittest.main()
