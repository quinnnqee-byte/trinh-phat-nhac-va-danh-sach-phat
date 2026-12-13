import unittest
from models.song import Song
from core.playlist import Playlist
from core.player import Player


class TestPlayer(unittest.TestCase):
    def setUp(self):
        self.pl = Playlist()
        self.n1 = self.pl.add_song(Song("Song 1", "A", 100))
        self.n2 = self.pl.add_song(Song("Song 2", "B", 200))
        self.n3 = self.pl.add_song(Song("Song 3", "C", 300))
        self.player = Player(self.pl)

    def test_empty_playlist_player(self):
        empty_pl = Playlist()
        p = Player(empty_pl)
        self.assertIsNone(p.playing)
        self.assertIsNone(p.next())
        self.assertIsNone(p.previous())

    def test_next_and_repeat_modes(self):
        # Mặc định REPEAT_OFF: n1 -> n2 -> n3 -> None
        self.assertIs(self.player.playing, self.n1)
        self.assertIs(self.player.next(), self.n2)
        self.assertIs(self.player.next(), self.n3)
        self.assertIsNone(self.player.next())

        # REPEAT_ALL: từ n3 quay về n1
        self.player.set_repeat(Player.REPEAT_ALL)
        self.assertIs(self.player.next(), self.n1)

        # REPEAT_ONE: giữ nguyên n1
        self.player.set_repeat(Player.REPEAT_ONE)
        self.assertIs(self.player.next(), self.n1)
        self.assertIs(self.player.next(), self.n1)

    def test_queue_fifo_priority_and_return_to_playlist(self):
        # Đang ở n1, thêm n3 rồi n1 vào Queue
        self.player.add_to_queue(self.n3)
        self.player.add_to_queue(self.n1)

        # Ưu tiên lấy từ Queue theo FIFO
        self.assertIs(self.player.next(), self.n3)
        self.assertIs(self.player.next(), self.n1)

        # Queue đã rỗng -> quay lại tiếp tục từ context_pos (n1) sang n2
        self.assertIs(self.player.next(), self.n2)

    def test_history_lifo_previous(self):
        self.player.next()  # n1 -> n2 (history: [n1])
        self.player.next()  # n2 -> n3 (history: [n2, n1])

        self.assertIs(self.player.previous(), self.n2)
        self.assertIs(self.player.previous(), self.n1)
        # History rỗng -> giữ nguyên bài hiện tại
        self.assertIsNone(self.player.previous())

    def test_remove_playing_sotest_remove_playing_song_keeps_playing_until_next(self):
        # Đang phát n1 -> xóa n1 phải chuyển sang n2
        self.player.remove_song(self.n1)
        self.assertIs(self.player.playing, self.n1)
        self.assertIs(self.player.context_pos, self.n2)
        self.assertEqual(self.pl.size, 2)

    def test_remove_song_in_queue(self):
        self.player.add_to_queue(self.n3)
        self.player.remove_song(self.n3)

        # n3 phải bị loại khỏi Queue, next() sẽ đi sang n2
        self.assertTrue(self.player.queue.is_empty())
        self.assertIs(self.player.next(), self.n2)

    def test_remove_context_pos_while_playing_queue(self):
        # Đang ở n1 (context_pos = n1), thêm n3 vào Queue và phát n3
        self.player.add_to_queue(self.n3)
        self.player.next()  # playing = n3, context_pos = n1

        # Xóa n1 (là context_pos) -> context_pos cập nhật sang n2
        self.player.remove_song(self.n1)
        self.assertIs(self.player.playing, self.n3)
        self.assertIs(self.player.context_pos, self.n2)

    def test_remove_all_songs(self):
        self.player.remove_song(self.n1)
        self.player.remove_song(self.n2)
        self.player.remove_song(self.n3)

        self.assertTrue(self.pl.is_empty())
        self.assertIsNone(self.player.playing)
        self.assertIsNone(self.player.context_pos)

    def test_add_song_after_current(self):
        # Đang ở n1, chèn bài mới ngay sau n1
        new_node = self.player.add_song(Song("Inserted", "D", 150), after_current=True)
        self.assertIs(self.player.next(), new_node)
        self.assertIs(self.player.next(), self.n2)

    def test_repeat_one_auto_vs_manual_next(self):
        self.player.set_repeat(Player.REPEAT_ONE)
        # Tự kết thúc bài -> phát lại n1
        self.assertIs(self.player.next(auto=True), self.n1)
        # Người dùng bấm "Sau" -> vẫn chuyển sang n2
        self.assertIs(self.player.next(auto=False), self.n2)

    def test_cycle_repeat(self):
        self.assertEqual(self.player.repeat_mode, Player.REPEAT_OFF)
        self.assertEqual(self.player.cycle_repeat(), Player.REPEAT_ALL)
        self.assertEqual(self.player.cycle_repeat(), Player.REPEAT_ONE)
        self.assertEqual(self.player.cycle_repeat(), Player.REPEAT_OFF)    


if __name__ == "__main__":
    unittest.main()
