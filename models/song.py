class Song:
    def __init__(self, name: str, artist: str, duration: int):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Tên bài hát không được rỗng và phải là chuỗi.")
        if not isinstance(artist, str) or not artist.strip():
            raise ValueError("Tên nghệ sĩ không được rỗng và phải là chuỗi.")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration < 0:
            raise ValueError("Thời lượng phải là số không âm (tính bằng giây).")

        self.name = name.strip()
        self.artist = artist.strip()
        self.duration = int(duration)

    def __repr__(self):
        return f"Song(name='{self.name}', artist='{self.artist}', duration={self.duration}s)"
