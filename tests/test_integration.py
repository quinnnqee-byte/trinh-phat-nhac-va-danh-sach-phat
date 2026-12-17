"""Kiểm thử tích hợp: CSV -> Playlist -> Player -> Sort/Shuffle -> Stats (mục 9).

Chạy:  python -m unittest discover -s tests -v   (hoặc: pytest)
"""
import os
import tempfile
import unittest

from algorithms.bst import build_from_playlist
from algorithms.sorting import merge_sort_list
from algorithms.statistics import top_artists
from integration import IntegratedPlayer as Player
from data.csv_handler import CSVError, load_playlist, read_songs_csv, songs_to_playlist, write_songs_csv
from data.generator import generate_songs
from data.validator import validate_song
from experiments import benchmark, shuffle_frequency
from integration import shuffle_adapter
from models.song import Song


def assert_circle(tc, playlist):
    """Danh sách đôi vòng hợp lệ: đi tiến/lùi đúng size bước và quay về điểm xuất phát."""
    if playlist.is_empty():
        tc.assertIsNone(playlist.head)
        tc.assertIsNone(playlist.tail)
        return []
    tc.assertIs(playlist.head.prev, playlist.tail)
    tc.assertIs(playlist.tail.next, playlist.head)
    nodes, cur = [], playlist.head
    for _ in range(playlist.size):
        tc.assertIs(cur.next.prev, cur)
        nodes.append(cur)
        cur = cur.next
    tc.assertIs(cur, playlist.head)
    return nodes


def make_playlist(*specs):
    return songs_to_playlist([Song(n, a, d) for n, a, d in specs])


class ValidatorTests(unittest.TestCase):
    def test_valid_forms(self):
        self.assertEqual(validate_song("A", "B", "215")[0].duration, 215)
        self.assertEqual(validate_song("A", "B", "3:35")[0].duration, 215)

    def test_invalid(self):
        for args in [("", "B", 10), ("A", " ", 10), ("A", "B", -1), ("A", "B", "abc"),
                     ("A", "B", "nan"), ("A", "B", "1:99"), ("A", "B", 10 ** 9), ("A", "B", True)]:
            song, err = validate_song(*args)
            self.assertIsNone(song, args)
            self.assertTrue(err, args)


class CsvTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def path(self, name):
        return os.path.join(self.dir.name, name)

    def test_roundtrip_vietnamese(self):
        songs = [Song("Nơi Này Có Anh", "Sơn Tùng M-TP", 260), Song("Đừng Quên Tên Anh", "Hoa Vinh", 300)]
        write_songs_csv(self.path("a.csv"), songs)
        back, errors = read_songs_csv(self.path("a.csv"))
        self.assertEqual(errors, [])
        self.assertEqual([(s.name, s.artist, s.duration) for s in back],
                         [(s.name, s.artist, s.duration) for s in songs])

    def test_bad_rows_are_reported_not_fatal(self):
        with open(self.path("b.csv"), "w", encoding="utf-8") as f:
            f.write("name,artist,duration\nOK,X,100\n,Y,100\nZ,W,-5\nQ,R,abc\nGood,G,2:00\n")
        songs, errors = read_songs_csv(self.path("b.csv"))
        self.assertEqual([s.name for s in songs], ["OK", "Good"])
        self.assertEqual(len(errors), 3)

    def test_fatal_errors(self):
        with self.assertRaises(CSVError):
            read_songs_csv(self.path("missing.csv"))
        with open(self.path("c.csv"), "w", encoding="utf-8") as f:
            f.write("a,b\n1,2\n")
        with self.assertRaises(CSVError):
            read_songs_csv(self.path("c.csv"))
        with open(self.path("d.csv"), "wb") as f:
            f.write("name,artist,duration\nà,b,1\n".encode("utf-16"))
        with self.assertRaises(CSVError):
            read_songs_csv(self.path("d.csv"))


class GeneratorTests(unittest.TestCase):
    def test_deterministic_and_has_duplicates(self):
        a, b = generate_songs(500, seed=1), generate_songs(500, seed=1)
        self.assertEqual([repr(s) for s in a], [repr(s) for s in b])
        names = [s.name for s in a]
        self.assertLess(len(set(names)), len(names))

    def test_bad_args(self):
        with self.assertRaises(ValueError):
            generate_songs(-1)


class PlayerFlowTests(unittest.TestCase):
    def test_next_stops_when_repeat_off(self):
        pl = make_playlist(("a", "x", 1), ("b", "x", 2), ("c", "x", 3))
        p = Player(pl)
        self.assertEqual(p.playing.song.name, "a")
        self.assertEqual([getattr(p.next(), "song", None) and p.playing.song.name for _ in range(2)], ["b", "c"])
        self.assertIsNone(p.next())

    def test_repeat_all_wraps_and_repeat_one(self):
        pl = make_playlist(("a", "x", 1), ("b", "x", 2), ("c", "x", 3))
        p = Player(pl)
        p.set_repeat(Player.REPEAT_ALL)
        self.assertEqual([p.next().song.name for _ in range(3)], ["b", "c", "a"])
        p.set_repeat(Player.REPEAT_ONE)
        self.assertEqual(p.next(auto=True).song.name, "a")
        self.assertEqual(p.next(auto=False).song.name, "b")

    def test_queue_has_priority_then_previous(self):
        pl = make_playlist(("a", "x", 1), ("b", "x", 2), ("c", "x", 3))
        p = Player(pl)
        c = pl.to_array()[2]
        p.add_to_queue(c)
        self.assertIs(p.next(), c)
        self.assertTrue(p.queue.is_empty())
        self.assertEqual(p.previous().song.name, "a")

    def test_remove_playing_song_then_shuffle_and_sort(self):
        pl = make_playlist(*[(f"s{i}", f"a{i % 3}", 10 + i) for i in range(6)])
        p = Player(pl)
        p.remove_song(p.playing)  # bài đang phát bị gỡ khỏi playlist
        p.shuffle(shuffle_adapter, seed=1)  # không được ném ValueError
        p.sort(merge_sort_list, "name")
        self.assertEqual(len(assert_circle(self, pl)), 5)

    def test_remove_song_cleans_history(self):
        """Kiểm tra lớp tích hợp P3 loại bài đã xóa khỏi lịch sử."""
        pl = make_playlist(("a", "x", 1), ("b", "x", 2), ("c", "x", 3))
        p = Player(pl)
        first = p.playing
        p.next()
        p.remove_song(first)
        self.assertNotIn(first, p.history.get_history())


class SortShuffleStatsTests(unittest.TestCase):
    def setUp(self):
        self.songs = generate_songs(300, seed=5)
        self.pl = songs_to_playlist(self.songs)

    def test_sort_each_criterion(self):
        keys = {"name": lambda s: (s.name.lower(), s.artist.lower(), s.duration),
                "artist": lambda s: (s.artist.lower(), s.name.lower(), s.duration),
                "duration": lambda s: (s.duration, s.name.lower(), s.artist.lower())}
        for crit, key in keys.items():
            pl = songs_to_playlist(self.songs)
            merge_sort_list(pl, crit)
            nodes = assert_circle(self, pl)
            self.assertEqual(len(nodes), 300)
            self.assertEqual([n.song for n in nodes], sorted(self.songs, key=key))

    def test_shuffle_keeps_playing_first_and_all_nodes(self):
        p = Player(self.pl)
        before = {id(n) for n in self.pl.to_array()}
        p.next()
        playing = p.playing
        p.shuffle(shuffle_adapter, seed=3)
        nodes = assert_circle(self, self.pl)
        self.assertIs(nodes[0], playing)
        self.assertEqual({id(n) for n in nodes}, before)

    def test_stats_consistent_with_playlist(self):
        ranked = top_artists(build_from_playlist(self.pl))
        self.assertEqual(sum(d for _, d in ranked), self.pl.total_duration())
        self.assertEqual([d for _, d in ranked], sorted((d for _, d in ranked), reverse=True))
        self.assertEqual(len(top_artists(build_from_playlist(self.pl), 3)), 3)


class ExperimentTests(unittest.TestCase):
    def test_benchmark_row(self):
        row = benchmark.run(generate_songs(200, seed=1), repeats=2)
        self.assertEqual(row["n"], 200)
        self.assertGreater(row["array_s"], 0)
        self.assertGreater(row["list_s"], 0)

    def test_shuffle_frequency_detects_bias(self):
        good, _ = shuffle_frequency.collect_playlist(8, 8000, seed=1)
        bad, _ = shuffle_frequency.collect_naive(8, 8000, seed=1)
        self.assertGreater(shuffle_frequency.analyze(good, 8000)["p_value"], 0.001)
        self.assertLess(shuffle_frequency.analyze(bad, 8000)["p_value"], 0.001)


class AdditionalTests(unittest.TestCase):
    def test_invalid_parameters(self):
        for fn in (lambda: generate_songs(3, n_artists=0),
                   lambda: benchmark.run([], 0),
                   lambda: shuffle_frequency.collect_playlist(10, 0)):
            with self.assertRaises(ValueError):
                fn()

    def test_removed_playing_not_reinserted_in_history(self):
        p = Player(make_playlist(("a", "x", 1), ("b", "x", 2)))
        old = p.playing
        p.remove_song(old)
        p.next()
        self.assertNotIn(old, p.history.get_history())

    def test_fixed_shuffle(self):
        counts, fixed = shuffle_frequency.collect_playlist(10, 100, seed=42, keep_playing=True)
        self.assertTrue(fixed)
        self.assertEqual(counts[0], [100] + [0]*9)
        self.assertTrue(all(sum(row) == 100 for row in counts))

    def test_array_matches_linked(self):
        from algorithms.sorting import merge_sort_array
        pl = songs_to_playlist(generate_songs(100, seed=42))
        expected = merge_sort_array(pl.to_array(), "duration")
        merge_sort_list(pl, "duration")
        self.assertEqual(expected, pl.to_array())


if __name__ == "__main__":
    unittest.main()
