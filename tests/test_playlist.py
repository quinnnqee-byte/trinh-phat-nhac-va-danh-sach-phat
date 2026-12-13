import unittest
from models.song import Song
from core.playlist import Playlist


class TestPlaylist(unittest.TestCase):
    def setUp(self):
        self.pl = Playlist()
        self.s1 = Song("Song A", "Artist 1", 180)
        self.s2 = Song("Song B", "Artist 2", 200)
        self.s3 = Song("Song C", "Artist 1", 240)

    def test_song_validation(self):
        with self.assertRaises(ValueError):
            Song("", "Artist", 100)
        with self.assertRaises(ValueError):
            Song("Name", "   ", 100)
        with self.assertRaises(ValueError):
            Song("Name", "Artist", -10)
        with self.assertRaises(ValueError):
            Song("Name", "Artist", "120")

    def test_init_empty(self):
        self.assertTrue(self.pl.is_empty())
        self.assertIsNone(self.pl.head)
        self.assertIsNone(self.pl.tail)
        self.assertEqual(self.pl.size, 0)
        self.assertEqual(self.pl.total_duration(), 0)

    def test_single_node_circular(self):
        n1 = self.pl.add_song(self.s1)
        self.assertEqual(self.pl.size, 1)
        self.assertIs(self.pl.head, n1)
        self.assertIs(self.pl.tail, n1)
        self.assertIs(n1.next, n1)
        self.assertIs(n1.prev, n1)

    def test_add_end_and_after_node(self):
        n1 = self.pl.add_song(self.s1)
        n3 = self.pl.add_song(self.s3)
        n2 = self.pl.add_song(self.s2, after=n1)  # Chèn giữa n1 và n3

        self.assertEqual(self.pl.size, 3)
        self.assertIs(self.pl.head, n1)
        self.assertIs(self.pl.tail, n3)

        # Kiểm tra liên kết hai chiều và tính vòng tròn
        self.assertIs(n1.next, n2)
        self.assertIs(n2.prev, n1)
        self.assertIs(n2.next, n3)
        self.assertIs(n3.prev, n2)
        self.assertIs(n3.next, n1)
        self.assertIs(n1.prev, n3)

    def test_remove_head_middle_tail_and_single(self):
        n1 = self.pl.add_song(self.s1)
        n2 = self.pl.add_song(self.s2)
        n3 = self.pl.add_song(self.s3)

        # Xóa giữa
        self.pl.remove_song(n2)
        self.assertEqual(self.pl.size, 2)
        self.assertIs(n1.next, n3)
        self.assertIs(n3.prev, n1)

        # Xóa đầu
        self.pl.remove_song(n1)
        self.assertEqual(self.pl.size, 1)
        self.assertIs(self.pl.head, n3)
        self.assertIs(self.pl.tail, n3)
        self.assertIs(n3.next, n3)
        self.assertIs(n3.prev, n3)

        # Xóa phần tử cuối cùng còn lại
        self.pl.remove_song(n3)
        self.assertTrue(self.pl.is_empty())
        self.assertIsNone(self.pl.head)
        self.assertIsNone(self.pl.tail)

    def test_to_array_and_from_array_reuse_nodes(self):
        n1 = self.pl.add_song(self.s1)
        n2 = self.pl.add_song(self.s2)
        n3 = self.pl.add_song(self.s3)

        arr = self.pl.to_array()
        self.assertEqual(len(arr), 3)
        self.assertIs(arr[0], n1)
        self.assertIs(arr[1], n2)
        self.assertIs(arr[2], n3)

        # Đảo thứ tự mảng và dựng lại bằng chính các Node cũ
        reversed_arr = [n3, n2, n1]
        self.pl.from_array(reversed_arr)

        self.assertIs(self.pl.head, n3)
        self.assertIs(self.pl.tail, n1)
        self.assertIs(n3.next, n2)
        self.assertIs(n2.next, n1)
        self.assertIs(n1.next, n3)
        self.assertIs(n3.prev, n1)

    def test_break_and_close_circle(self):
        n1 = self.pl.add_song(self.s1)
        n2 = self.pl.add_song(self.s2)

        self.pl.break_circle()
        self.assertIsNone(n1.prev)
        self.assertIsNone(n2.next)

        self.pl.close_circle()
        self.assertIs(n1.prev, n2)
        self.assertIs(n2.next, n1)

    def test_merge_playlists(self):
        pl2 = Playlist()
        n1 = self.pl.add_song(self.s1)
        n2 = pl2.add_song(self.s2)
        n3 = pl2.add_song(self.s3)

        self.pl.merge(pl2)
        self.assertEqual(self.pl.size, 3)
        self.assertTrue(pl2.is_empty())
        self.assertIs(self.pl.head, n1)
        self.assertIs(self.pl.tail, n3)
        self.assertIs(n1.next, n2)
        self.assertIs(n2.prev, n1)
        self.assertIs(n3.next, n1)
        self.assertIs(n1.prev, n3)

    def test_total_duration(self):
        self.pl.add_song(self.s1)
        self.pl.add_song(self.s2)
        self.pl.add_song(self.s3)
        self.assertEqual(self.pl.total_duration(), 620)


if __name__ == "__main__":
    unittest.main()
