"""Điểm khởi chạy (mục 8).

  python main.py                      # GUI với 30 bài sinh ngẫu nhiên
  python main.py --csv results/songs.csv
  python main.py --generate 500 --seed 7
  python main.py --cli                # menu dòng lệnh (khi không có tkinter)
"""
import argparse

from algorithms.bst import build_from_playlist
from algorithms.searching import linear_search
from algorithms.sorting import merge_sort_list
from algorithms.statistics import top_artists
from integration import IntegratedPlayer as Player
from data.csv_handler import CSVError, load_playlist, songs_to_playlist
from data.generator import generate_songs
from data.validator import validate_song
from integration import shuffle_adapter

HELP = ("list | next | auto | prev | repeat | shuffle | sort [name|artist|duration] | find <từ khóa> | "
        "queue <số thứ tự> | add | rm <số thứ tự> | stats | total | help | quit")


def _line(i, node, player):
    mark = ">" if node is player.playing else " "
    s = node.song
    return f"{mark}{i:>4}. {s.name} - {s.artist} ({s.duration}s)"


def cli(playlist):
    player = Player(playlist)
    print(HELP)
    while True:
        try:
            parts = input("> ").strip().split(maxsplit=1)
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not parts:
            continue
        cmd, arg = parts[0].lower(), (parts[1] if len(parts) > 1 else "")
        nodes = player.playlist.to_array()
        pick = lambda: nodes[int(arg) - 1] if arg.isdigit() and 1 <= int(arg) <= len(nodes) else None
        if cmd in ("quit", "q", "exit"):
            return
        elif cmd == "help":
            print(HELP)
        elif cmd == "list":
            for i, n in enumerate(nodes[:50], 1):
                print(_line(i, n, player))
            if len(nodes) > 50:
                print(f"... còn {len(nodes) - 50} bài")
            print(f"Hàng đợi: {[n.song.name for n in player.queue.to_list()]}")
        elif cmd in ("next", "auto"):
            n = player.next(auto=(cmd == "auto"))
            print("Đang phát:", n.song if n else "(hết danh sách)")
        elif cmd == "prev":
            n = player.previous()
            print("Đang phát:", n.song if n else "(lịch sử rỗng)")
        elif cmd == "repeat":
            print("Chế độ lặp:", player.cycle_repeat())
        elif cmd == "shuffle":
            player.shuffle(shuffle_adapter)
            print("Đã xáo trộn.")
        elif cmd == "sort":
            if arg and arg not in ("name", "artist", "duration"):
                print("Tiêu chí không hợp lệ.")
                continue
            player.sort(merge_sort_list, arg or "name")
            print("Đã sắp xếp.")
        elif cmd == "find":
            for n in linear_search(player.playlist, arg):
                print(" ", n.song)
        elif cmd == "queue":
            node = pick()
            player.add_to_queue(node) if node else print("Số thứ tự không hợp lệ.")
        elif cmd == "rm":
            node = pick()
            if node:
                player.remove_song(node)
            else:
                print("Số thứ tự không hợp lệ.")
        elif cmd == "add":
            song, err = validate_song(input("Tên: "), input("Nghệ sĩ: "), input("Thời lượng (giây/mm:ss): "))
            print(err) if err else player.add_song(song)
        elif cmd == "stats":
            if player.playlist.is_empty():
                print("Playlist trống.")
            for i, (a, d) in enumerate(top_artists(build_from_playlist(player.playlist), 10), 1):
                print(f"{i}. {a}: {d}s")
        elif cmd == "total":
            print("Tổng thời lượng:", player.playlist.total_duration(), "giây")
        else:
            print("Lệnh không hợp lệ.", HELP)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--csv", help="Nạp playlist từ file CSV")
    p.add_argument("--generate", type=int, metavar="N", help="Sinh N bài ngẫu nhiên")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--cli", action="store_true", help="Dùng menu dòng lệnh thay vì GUI")
    a = p.parse_args()

    if a.csv:
        try:
            playlist, errors = load_playlist(a.csv)
        except CSVError as exc:
            raise SystemExit(f"Lỗi: {exc}")
        for e in errors[:10]:
            print("Bỏ qua -", e)
        print(f"Đã nạp {playlist.size} bài từ {a.csv}")
    else:
        playlist = songs_to_playlist(generate_songs(30 if a.generate is None else a.generate, seed=a.seed))

    if not a.cli:
        try:
            from gui.app import run
            from tkinter import TclError
        except ImportError:
            print("Không có tkinter, chuyển sang chế độ dòng lệnh.")
        else:
            try:
                return run(playlist)
            except TclError as exc:
                print(f"Không mở được GUI: {exc}. Chuyển sang CLI.")
    cli(playlist)


if __name__ == "__main__":
    main()
