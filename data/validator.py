"""Kiểm tra dữ liệu bài hát trước khi đưa vào Playlist (mục 1)."""
import math

from models.song import Song

MAX_DURATION = 24 * 3600  # 1 bài không dài quá 24 giờ


def parse_duration(value):
    """Đổi '215', '215.0' hoặc '3:35' thành số giây. Sai định dạng -> ValueError."""
    if isinstance(value, str):
        text = value.strip()
        if ":" in text:
            minutes, _, seconds = text.partition(":")
            if minutes.isdigit() and seconds.isdigit() and int(seconds) < 60:
                return int(minutes) * 60 + int(seconds)
            raise ValueError("Thời lượng dạng mm:ss không hợp lệ.")
        try:
            return float(text)
        except ValueError:
            raise ValueError("Thời lượng phải là số (giây) hoặc mm:ss.") from None
    return value


def validate_song(name, artist, duration):
    """Trả về (song, None) nếu hợp lệ, ngược lại (None, thông báo lỗi)."""
    try:
        seconds = parse_duration(duration)
        if isinstance(seconds, float) and not math.isfinite(seconds):
            return None, "Thời lượng phải là số hữu hạn."
        song = Song(name, artist, seconds)  # Song tự kiểm tra rỗng / kiểu / âm
        if song.duration > MAX_DURATION:
            return None, f"Thời lượng quá lớn (tối đa {MAX_DURATION} giây)."
        return song, None
    except (ValueError, TypeError, OverflowError) as exc:
        return None, str(exc)


def validate_row(row):
    """Kiểm tra một dòng dict {'name','artist','duration'}."""
    return validate_song(row.get("name"), row.get("artist"), row.get("duration"))
