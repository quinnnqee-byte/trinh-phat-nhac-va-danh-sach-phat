"""Đọc / ghi CSV (UTF-8, hỗ trợ tiếng Việt) và dựng Playlist (mục 3)."""
import csv
import os

from core.playlist import Playlist
from data.validator import validate_row

FIELDS = ["name", "artist", "duration"]
_ALIASES = {
    "name": ("name", "ten", "tên", "tên bài hát", "title", "song"),
    "artist": ("artist", "nghe_si", "nghệ sĩ", "ca sĩ", "singer"),
    "duration": ("duration", "thoi_luong", "thời lượng", "length", "seconds"),
}


class CSVError(Exception):
    """Lỗi không thể đọc/ghi file (khác với lỗi từng dòng dữ liệu)."""


def _map_headers(fieldnames):
    mapping = {}
    for col in fieldnames or []:
        key = (col or "").strip().lower()
        for field, names in _ALIASES.items():
            if key in names:
                mapping[field] = col
    return mapping


def read_songs_csv(path):
    """Trả về (songs, errors). Dòng lỗi bị bỏ qua và ghi vào errors."""
    songs, errors = [], []
    try:
        # utf-8-sig: đọc được cả file có BOM do Excel xuất ra
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, strict=True)
            mapping = _map_headers(reader.fieldnames)
            missing = [k for k in FIELDS if k not in mapping]
            if missing:
                raise CSVError(f"Thiếu cột: {', '.join(missing)} (cần name, artist, duration).")
            for row in reader:
                line = reader.line_num
                if None in row:
                    errors.append(f"Dòng {line}: thừa cột")
                    continue
                data = {k: row.get(mapping[k]) for k in FIELDS}
                song, err = validate_row(data)
                if err:
                    errors.append(f"Dòng {line}: {err}")
                else:
                    songs.append(song)
    except FileNotFoundError:
        raise CSVError(f"Không tìm thấy file: {path}") from None
    except PermissionError:
        raise CSVError(f"Không có quyền đọc file: {path}") from None
    except UnicodeDecodeError:
        raise CSVError("File không phải UTF-8. Hãy lưu lại với mã hóa UTF-8.") from None
    except OSError as exc:
        raise CSVError(f"Không đọc được file: {exc}") from None
    except csv.Error as exc:
        raise CSVError(f"File CSV hỏng: {exc}") from None
    return songs, errors


def _ensure_parent(path):
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)


def write_dict_rows(path, fieldnames, rows):
    """Ghi list[dict] ra CSV (dùng chung cho bài hát và kết quả thực nghiệm)."""
    try:
        _ensure_parent(path)
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    except OSError as exc:
        raise CSVError(f"Không ghi được file {path}: {exc}") from None


def write_songs_csv(path, songs):
    rows = [{"name": s.name, "artist": s.artist, "duration": s.duration} for s in songs]
    write_dict_rows(path, FIELDS, rows)


def songs_to_playlist(songs):
    playlist = Playlist()
    for song in songs:
        playlist.add_song(song)
    return playlist


def load_playlist(path):
    """Đọc CSV -> (Playlist, errors)."""
    songs, errors = read_songs_csv(path)
    return songs_to_playlist(songs), errors
