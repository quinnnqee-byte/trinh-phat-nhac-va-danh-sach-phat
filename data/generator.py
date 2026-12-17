"""Sinh dữ liệu thực nghiệm có seed, cố ý tạo trùng tên / nghệ sĩ (mục 2)."""
import argparse
import random

from data.csv_handler import songs_to_playlist, write_songs_csv
from models.song import Song

ARTISTS = [
    "Sơn Tùng M-TP", "Mỹ Tâm", "Đen Vâu", "Hà Anh Tuấn", "Hoàng Thùy Linh",
    "Noo Phước Thịnh", "Bích Phương", "Min", "Erik", "Amee", "Tăng Duy Tân",
    "Vũ.", "Orange", "Phan Mạnh Quỳnh", "Trúc Nhân", "Chi Pu", "Jack",
    "Binz", "Suboi", "Văn Mai Hương", "Ngọt", "Cá Hồi Hoang", "Wren Evans",
    "Phương Ly", "Thanh Hưng", "Hòa Minzy", "Đức Phúc", "Lou Hoàng",
    "Nguyễn Hùng", "Trang",
]
WORDS = [
    "Mưa", "Nắng", "Gió", "Biển", "Đêm", "Ngày", "Em", "Anh", "Mùa", "Thu",
    "Xuân", "Hạ", "Đông", "Yêu", "Nhớ", "Quên", "Về", "Đi", "Phố", "Nhà",
    "Giấc Mơ", "Hoàng Hôn", "Bình Minh", "Con Đường", "Ký Ức", "Lặng Thinh",
]
MIN_DURATION, MAX_DURATION = 60, 480


def generate_songs(n, seed=None, n_artists=None, duplicate_rate=0.1):
    """Sinh n bài. duplicate_rate = xác suất bài mới trùng tên (và có thể cả nghệ sĩ)
    với một bài đã sinh. Cùng seed -> cùng dữ liệu."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n phải >= 0")
    if not 0 <= duplicate_rate <= 1:
        raise ValueError("duplicate_rate phải nằm trong [0, 1]")
    rng = random.Random(seed)
    if n_artists is not None and (not isinstance(n_artists, int) or isinstance(n_artists, bool) or n_artists <= 0):
        raise ValueError("n_artists phải là số nguyên dương")
    k = n_artists if n_artists is not None else max(3, int(n ** 0.5))
    artists = [ARTISTS[i] if i < len(ARTISTS) else f"Nghệ sĩ {i + 1}" for i in range(k)]

    songs = []
    for _ in range(n):
        if songs and rng.random() < duplicate_rate:
            base = rng.choice(songs)
            name = base.name
            artist = base.artist if rng.random() < 0.5 else rng.choice(artists)
        else:
            name = " ".join(rng.sample(WORDS, rng.randint(2, 3)))
            artist = rng.choice(artists)
        songs.append(Song(name, artist, rng.randint(MIN_DURATION, MAX_DURATION)))
    return songs


def generate_playlist(n, seed=None, **kwargs):
    return songs_to_playlist(generate_songs(n, seed=seed, **kwargs))


def main():
    p = argparse.ArgumentParser(description="Sinh file CSV bài hát.")
    p.add_argument("--n", type=int, default=1000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--duplicate-rate", type=float, default=0.1)
    p.add_argument("--out", default="results/songs.csv")
    a = p.parse_args()
    songs = generate_songs(a.n, seed=a.seed, duplicate_rate=a.duplicate_rate)
    write_songs_csv(a.out, songs)
    print(f"Đã ghi {len(songs)} bài vào {a.out}")


if __name__ == "__main__":
    main()
