 ##Giữ nguyên thứ tự các bài của B.

# Mặc định bỏ qua bài trùng (cùng tên + nghệ sĩ) như Spotify; đặt skip_duplicates=False để vẫn thêm.

#Độ phức tạp: O(n + m) thời gian, O(n) bộ nhớ phụ cho tập kiểm tra trùng

 # (n = số bài của A, m = số bài của B).

from data.csv_handler import load_playlist

def merge_playlist(player, other, skip_duplicates=True):

    """Gộp playlist `other` (đối tượng playlist) vào playlist đang phát của `player`.

    Trả về (số bài đã thêm, số bài trùng bị bỏ qua).
    """
    have = {(n.song.name, n.song.artist) for n in player.playlist.to_array()}

    added = skipped = 0
    for node in other.to_array():

        key = (node.song.name, node.song.artist)

        if skip_duplicates and key in have:

            skipped += 1

            continue

        player.add_song(node.song)


        added += 1

    return added, skipped

def merge_csv(player, path, skip_duplicates=True):

    """Đọc file CSV (playlist B) rồi gộp vào playlist đang phát.
31

32
    Trả về (số bài đã thêm, số bài trùng bỏ qua, danh sách dòng lỗi trong CSV).
33
    """

    other, errors = load_playlist(path)

    added, skipped = merge_playlist(player, other, skip_duplicates)

    return added, skipped, errors

