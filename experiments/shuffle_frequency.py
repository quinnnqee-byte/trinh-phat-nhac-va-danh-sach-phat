"""Kiểm tra Fisher-Yates có xáo đều không (mục 5).

Xáo nhiều lần, đếm bài i rơi vào vị trí j  ->  ma trận counts[i][j].
Nếu đều, mỗi ô xấp xỉ trials / n.

Chạy:  python -m experiments.shuffle_frequency --n 10 --trials 20000 --naive
"""
import argparse
import math
import random

from algorithms.shuffle import shuffle_playlist
from data.csv_handler import write_dict_rows
from data.generator import generate_playlist


def collect_playlist(n, trials, seed=None, keep_playing=False):
    """Xáo bằng shuffle_playlist thật của dự án. Trả về (counts, fixed_first)."""
    if n < 3 or trials <= 0:
        raise ValueError("Cần n >= 3 và trials > 0")
    rng = random.Random(seed)
    playlist = generate_playlist(n, seed=seed)
    index_of = {id(node): i for i, node in enumerate(playlist.to_array())}
    playing = playlist.head if keep_playing else None
    original = playlist.to_array()
    counts = [[0] * n for _ in range(n)]
    for _ in range(trials):
        # Mỗi phép thử bắt đầu từ cùng thứ tự ban đầu.
        playlist.from_array(original)
        shuffle_playlist(playlist, playing=playing, rng=rng)
        for pos, node in enumerate(playlist.to_array()):
            counts[index_of[id(node)]][pos] += 1
    return counts, keep_playing


def naive_shuffle(arr, rng):
    """Thuật toán SAI kinh điển (đổi với vị trí bất kỳ 0..n-1) - để đối chứng."""
    for i in range(len(arr)):
        j = rng.randint(0, len(arr) - 1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr


def collect_naive(n, trials, seed=None):
    if n < 3 or trials <= 0:
        raise ValueError("Cần n >= 3 và trials > 0")
    rng = random.Random(seed)
    counts = [[0] * n for _ in range(n)]
    for _ in range(trials):
        for pos, song in enumerate(naive_shuffle(list(range(n)), rng)):
            counts[song][pos] += 1
    return counts, False


def _p_value(chi2, df):
    """Xấp xỉ Wilson-Hilferty (đủ dùng khi df >= ~9), không cần scipy."""
    if df <= 0:
        return float("nan")
    z = ((chi2 / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
    return 0.5 * math.erfc(z / math.sqrt(2))


def analyze(counts, trials, fixed_first=False):
    """Thống kê độ đều. Nếu fixed_first, bỏ hàng/cột của bài được giữ ở vị trí 0."""
    n = len(counts)
    start = 1 if fixed_first else 0
    cells = [counts[i][j] for i in range(start, n) for j in range(start, n)]
    m = n - start
    if m < 2 or trials <= 0 or any(len(row) != n for row in counts):
        raise ValueError("Ma trận hoặc số lần thử không hợp lệ")
    expected = trials / m
    chi2 = sum((c - expected) ** 2 / expected for c in cells)
    # Tổng các ma trận hoán vị: chi2 * (m-1)/m ~ chi-square với (m-1)^2 bậc tự do
    stat = chi2 * (m - 1) / m
    df = (m - 1) ** 2
    return {
        "expected_per_cell": expected,
        "max_rel_deviation": max(abs(c - expected) / expected for c in cells),
        "chi2_adjusted": stat,
        "df": df,
        "p_value": _p_value(stat, df),
    }


def save_counts(path, counts):
    n = len(counts)
    fields = ["song"] + [f"pos_{j}" for j in range(n)]
    rows = [dict(zip(fields, [i] + row)) for i, row in enumerate(counts)]
    write_dict_rows(path, fields, rows)


def report(title, counts, trials, fixed_first=False):
    r = analyze(counts, trials, fixed_first)
    verdict = "Chưa đủ bằng chứng bác bỏ phân bố đều" if r["p_value"] > 0.01 else "Có bằng chứng lệch (p <= 0.01)"
    print(f"[{title}] kỳ vọng/ô = {r['expected_per_cell']:.1f}, lệch tối đa = {r['max_rel_deviation']:.1%}, "
          f"chi2 = {r['chi2_adjusted']:.1f} (df={r['df']}), p ≈ {r['p_value']:.3f} -> {verdict}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--n", type=int, default=10, help="số bài (10-50)")
    p.add_argument("--trials", type=int, default=20000)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--keep-playing", action="store_true", help="giữ bài đầu tiên ở vị trí 0")
    p.add_argument("--naive", action="store_true", help="chạy thêm thuật toán sai để đối chứng")
    p.add_argument("--out", default="results/shuffle_counts.csv")
    a = p.parse_args()
    if a.trials <= 0:
        p.error("trials phải > 0")
    if a.n < 3:
        raise SystemExit("n phải >= 3")

    counts, fixed = collect_playlist(a.n, a.trials, a.seed, a.keep_playing)
    save_counts(a.out, counts)
    report("Fisher-Yates", counts, a.trials, fixed)
    if a.naive:
        naive, _ = collect_naive(a.n, a.trials, a.seed)
        save_counts(a.out.replace(".csv", "_naive.csv"), naive)
        report("Naive (sai)", naive, a.trials)
    print(f"Đã ghi {a.out}")


if __name__ == "__main__":
    main()
