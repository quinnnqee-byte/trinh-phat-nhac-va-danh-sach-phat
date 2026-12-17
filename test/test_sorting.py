import unittest
from algorithms.sorting import merge_sort_list, merge_sort_array
from test.helpers_p2 import make_playlist, random_rows, assert_circular_ok


def ref_key(criterion):
    if criterion == "name":
        return lambda n: (n.song.name.lower(), n.song.artist.lower(), n.song.duration)
    if criterion == "artist":
        return lambda n: (n.song.artist.lower(), n.song.name.lower(), n.song.duration)
    return lambda n: (n.song.duration, n.song.name.lower(), n.song.artist.lower())


class TestSorting(unittest.TestCase):
    def test_empty_and_single(self):
        pl = make_playlist([])
        merge_sort_list(pl, "name"); assert_circular_ok(self, pl)
        self.assertEqual(merge_sort_array([], "name"), [])
        pl = make_playlist([("A", "X", 5)])
        merge_sort_list(pl, "name"); assert_circular_ok(self, pl)
        self.assertIs(pl.head.next, pl.head)
        self.assertEqual(len(merge_sort_array(pl.to_array(), "name")), 1)

    def test_matches_reference_all_criteria(self):
        for crit in ("name", "artist", "duration"):
            for n in (2, 3, 10, 257, 2000):
                pl = make_playlist(random_rows(n, seed=n))
                before = pl.to_array()
                expected = sorted(before, key=ref_key(crit))   # sorted ổn định
                merge_sort_list(pl, crit)
                assert_circular_ok(self, pl)
                got = pl.to_array()
                self.assertEqual(len(got), n)
                for a, b in zip(got, expected):
                    self.assertIs(a, b)                         # đúng thứ tự + ổn định
                arr = merge_sort_array(before, crit)
                for a, b in zip(arr, expected):
                    self.assertIs(a, b)

    def test_array_does_not_modify_input(self):
        pl = make_playlist(random_rows(50))
        arr = pl.to_array(); copy = list(arr)
        merge_sort_array(arr, "name")
        self.assertEqual([id(x) for x in arr], [id(x) for x in copy])

    def test_reuses_old_nodes(self):
        pl = make_playlist(random_rows(300))
        ids = {id(n) for n in pl.to_array()}
        merge_sort_list(pl, "artist")
        self.assertEqual({id(n) for n in pl.to_array()}, ids)

    def test_all_same_name_uses_secondary_keys(self):
        rows = [("Same", "B", 3), ("Same", "A", 9), ("Same", "A", 1), ("Same", "C", 2)]
        pl = make_playlist(rows); merge_sort_list(pl, "name")
        got = [(n.song.artist, n.song.duration) for n in pl.to_array()]
        self.assertEqual(got, [("A", 1), ("A", 9), ("B", 3), ("C", 2)])

    def test_all_same_duration_by_duration_uses_name_then_artist(self):
        rows = [("b", "x", 5), ("a", "z", 5), ("a", "y", 5)]
        pl = make_playlist(rows); merge_sort_list(pl, "duration")
        got = [(n.song.name, n.song.artist) for n in pl.to_array()]
        self.assertEqual(got, [("a", "y"), ("a", "z"), ("b", "x")])

    def test_stability_identical_keys(self):
        pl = make_playlist([("S", "A", 1)] * 6)       # 6 bài hoàn toàn giống nhau
        before = pl.to_array()
        merge_sort_list(pl, "name")
        for a, b in zip(pl.to_array(), before):
            self.assertIs(a, b)

    def test_case_insensitive(self):
        pl = make_playlist([("banana", "x", 1), ("Apple", "x", 1), ("cherry", "x", 1)])
        merge_sort_list(pl, "name")
        self.assertEqual([n.song.name for n in pl.to_array()], ["Apple", "banana", "cherry"])

    def test_already_sorted_and_reverse(self):
        rows = [("S%03d" % i, "A", i) for i in range(100)]
        for r in (rows, rows[::-1]):
            pl = make_playlist(r); merge_sort_list(pl, "name")
            self.assertEqual([n.song.name for n in pl.to_array()], sorted(x[0] for x in rows))
            assert_circular_ok(self, pl)

    def test_playing_pointer_still_valid(self):
        pl = make_playlist(random_rows(100))
        playing = pl.head.next.next
        merge_sort_list(pl, "name")
        self.assertIn(playing, pl.to_array())          # cùng Node, vẫn nằm trong list

    def test_invalid_criterion(self):
        with self.assertRaises(ValueError):
            merge_sort_array([], "xyz")

    def test_large_100k(self):
        pl = make_playlist(random_rows(100000, seed=7, n_names=5000, n_artists=800, max_dur=300))
        merge_sort_list(pl, "duration")
        assert_circular_ok(self, pl)
        arr = pl.to_array()
        for i in range(len(arr) - 1):
            self.assertLessEqual(ref_key("duration")(arr[i]), ref_key("duration")(arr[i + 1]))


if __name__ == "__main__":
    unittest.main()
