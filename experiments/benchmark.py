"""So sánh Merge Sort trên mảng và trên danh sách móc nối đôi vòng (mục 4).

Chạy:  python -m experiments.benchmark --sizes 1000 10000 100000 --repeats 5
"""
import argparse
import statistics
import time

from algorithms.sorting import merge_sort_array, merge_sort_list
from data.csv_handler import CSVError, read_songs_csv, songs_to_playlist, write_dict_rows
from data.generator import generate_songs

FIELDS = ["n", "array_s", "list_s", "ratio_list_over_array"]


def _time(fn):
    t0 = time.perf_counter()
    fn()
    return time.perf_counter() - t0


def bench_array(songs, criterion):
    nodes = songs_to_playlist(songs).to_array()  # dựng ngoài đoạn đo
    return _time(lambda: merge_sort_array(nodes, criterion))


def bench_list(songs, criterion):
    playlist = songs_to_playlist(songs)  # bản sao mới: merge_sort_list sửa con trỏ tại chỗ
    return _time(lambda: merge_sort_list(playlist, criterion))


def run(songs, repeats=5, criterion="name"):
    """Chạy `repeats` lần cho mỗi cách, lấy median (bền với nhiễu hệ điều hành)."""
    if repeats <= 0 or not songs:
        raise ValueError("Cần dữ liệu không rỗng và repeats > 0")
    arr, lst = [], []
    # Đảo thứ tự đo để giảm thiên lệch do máy nóng hoặc cache.
    for i in range(repeats):
        if i % 2 == 0:
            arr.append(bench_array(songs, criterion))
            lst.append(bench_list(songs, criterion))
        else:
            lst.append(bench_list(songs, criterion))
            arr.append(bench_array(songs, criterion))
    a, l = statistics.median(arr), statistics.median(lst)
    return {"n": len(songs), "array_s": a, "list_s": l, "ratio_list_over_array": l / a if a else float("nan")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sizes", type=int, nargs="+", default=[1000, 3000, 10000, 30000, 100000])
    p.add_argument("--repeats", type=int, default=5)
    p.add_argument("--criterion", default="name", choices=["name", "artist", "duration"])
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--csv", help="Dùng file CSV có sẵn thay vì sinh dữ liệu")
    p.add_argument("--out", default="results/benchmark.csv")
    a = p.parse_args()

    if a.csv:
        try:
            songs, errs = read_songs_csv(a.csv)
        except CSVError as exc:
            raise SystemExit(f"Lỗi: {exc}")
        datasets = [songs]
    else:
        datasets = [generate_songs(n, seed=a.seed) for n in a.sizes]

    rows = []
    print(f"{'n':>8} {'mảng (s)':>12} {'DSLK (s)':>12} {'DSLK/mảng':>10}")
    for songs in datasets:
        r = run(songs, a.repeats, a.criterion)
        rows.append(r)
        print(f"{r['n']:>8} {r['array_s']:>12.5f} {r['list_s']:>12.5f} {r['ratio_list_over_array']:>10.2f}")
    write_dict_rows(a.out, FIELDS, rows)
    print(f"Đã ghi {a.out}")


if __name__ == "__main__":
    main()
