
import unittest

from algorithms.bst import build_from_playlist

from algorithms.statistics import artist_durations, artist_durations_from_playlist, top_artists

from test.helpers_p2 import make_playlist

class TestStatistics(unittest.TestCase):

    def setUp(self):

        self.pl = make_playlist([

            ("a", "Chi", 70), ("b", "An", 100), ("c", "an", 50),

            ("d", "Binh", 30), ("e", "Binh", 20), ("f", "Dung", 150),
        ])

        self.bst = build_from_playlist(self.pl)

    def test_artist_durations_alphabetical(self):

        self.assertEqual(artist_durations(self.bst),

                         [("An", 150), ("Binh", 50), ("Chi", 70), ("Dung", 150)])

    def test_from_playlist_same(self):

        self.assertEqual(artist_durations_from_playlist(self.pl), artist_durations(self.bst))



    def test_top_all_desc_tie_by_name(self):

        self.assertEqual(top_artists(self.bst),

                         [("An", 150), ("Dung", 150), ("Chi", 70), ("Binh", 50)])



    def test_top_k(self):

        self.assertEqual(top_artists(self.bst, 2), [("An", 150), ("Dung", 150)])

        self.assertEqual(top_artists(self.bst, 0), [])

        self.assertEqual(len(top_artists(self.bst, 99)), 4)

    def test_negative_k(self):

        with self.assertRaises(ValueError):

            top_artists(self.bst, -1)

    def test_total_equals_playlist_total(self):

        grand = 0

        for _, total in artist_durations(self.bst):

            grand += total

        self.assertEqual(grand, self.pl.total_duration())

    def test_empty(self):

        empty = build_from_playlist(make_playlist([]))

        self.assertEqual(artist_durations(empty), [])

        self.assertEqual(top_artists(empty, 3), [])

if __name__ == "__main__":

    unittest.main()