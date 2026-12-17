import random
import unittest
from algorithms.shuffle import fisher_yates, shuffle_playlist, shuffle_all
from test.helpers_p2 import make_playlist, assert_circular_ok


class TestShuffle(unittest.TestCase):
    def setUp(self):
        self.pl = make_playlist([("S%d" % i, "A", i + 1) for i in range(20)])

    def test_empty_and_single(self):
        pl = make_playlist([]); shuffle_all(pl, seed=1); assert_circular_ok(self, pl)
        pl = make_playlist([("A", "X", 1)]); shuffle_playlist(pl, pl.head, seed=1)
        assert_circular_ok(self, pl)

    def test_no_loss_no_duplicate_same_nodes(self):
        ids = sorted(id(n) for n in self.pl.to_array())
        shuffle_all(self.pl, seed=5)
        assert_circular_ok(self, self.pl)
        self.assertEqual(sorted(id(n) for n in self.pl.to_array()), ids)
        self.assertEqual(self.pl.size, 20)

    def test_seed_reproducible(self):
        a = make_playlist([("S%d" % i, "A", 1) for i in range(30)])
        b = make_playlist([("S%d" % i, "A", 1) for i in range(30)])
        shuffle_all(a, seed=42); shuffle_all(b, seed=42)
        self.assertEqual([n.song.name for n in a.to_array()], [n.song.name for n in b.to_array()])

    def test_rng_object_reproducible(self):
        x = fisher_yates(list(range(50)), rng=random.Random(9))
        y = fisher_yates(list(range(50)), rng=random.Random(9))
        self.assertEqual(x, y)

    def test_different_seeds_differ(self):
        a = fisher_yates(list(range(50)), seed=1)
        b = fisher_yates(list(range(50)), seed=2)
        self.assertNotEqual(a, b)

    def test_keep_playing_first(self):
        for seed in range(20):
            pl = make_playlist([("S%d" % i, "A", 1) for i in range(15)])
            playing = pl.to_array()[7]
            shuffle_playlist(pl, playing=playing, seed=seed)
            self.assertIs(pl.head, playing)
            assert_circular_ok(self, pl)
            self.assertEqual(pl.size, 15)

    def test_playing_not_in_playlist(self):
        other = make_playlist([("Z", "Z", 1)]).head
        with self.assertRaises(ValueError):
            shuffle_playlist(self.pl, playing=other, seed=1)

    def test_empty_array_and_one(self):
        self.assertEqual(fisher_yates([], seed=1), [])
        self.assertEqual(fisher_yates([1], seed=1), [1])

    def test_uniform_positions(self):
        """3 phần tử, 6000 lần xáo: mỗi hoán vị ~1000 lần."""
        counts = {}
        rng = random.Random(123)
        for _ in range(6000):
            p = tuple(fisher_yates([0, 1, 2], rng=rng))
            counts[p] = counts.get(p, 0) + 1
        self.assertEqual(len(counts), 6)
        for c in counts.values():
            self.assertTrue(850 < c < 1150, counts)

    def test_uniform_when_playing_fixed(self):
        counts = {}
        rng = random.Random(5)
        for _ in range(4000):
            arr = [0, 1, 2, 3]
            fisher_yates(arr, rng=rng, start=1)
            self.assertEqual(arr[0], 0)
            counts[tuple(arr)] = counts.get(tuple(arr), 0) + 1
        self.assertEqual(len(counts), 6)
        for c in counts.values():
            self.assertTrue(540 < c < 800, counts)


if __name__ == "__main__":
    unittest.main()
