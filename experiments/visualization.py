"""Vẽ biểu đồ cho báo cáo / slide (mục 6).

  python -m experiments.visualization bench   --csv results/benchmark.csv
  python -m experiments.visualization heatmap --csv results/shuffle_counts.csv
  python -m experiments.visualization artists --csv results/songs.csv --k 10
Thêm --show để mở cửa sổ; mặc định chỉ lưu ảnh PNG.
"""
import argparse
import csv
from pathlib import Path

import numpy as np

from algorithms.bst import build_from_playlist
from algorithms.statistics import top_artists
from data.csv_handler import CSVError, load_playlist


def _plt(show):
    import matplotlib
    if not show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _read_columns(path):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def plot_benchmark(csv_path, out, show=False):
    """Log-log: độ dốc ~1 nghĩa là gần tuyến tính (O(n log n) trông dốc hơn 1 một chút)."""
    rows = _read_columns(csv_path)
    n = np.array([float(r["n"]) for r in rows])
    if not len(n) or np.any(n < 2) or any(float(r[c]) <= 0 for r in rows for c in ("array_s", "list_s")):
        raise ValueError("Log-log cần n >= 2 và thời gian dương")
    plt = _plt(show)
    fig, ax = plt.subplots(figsize=(7, 5))
    for col, label, marker in (("array_s", "Merge Sort trên mảng", "o"), ("list_s", "Merge Sort trên DSLK đôi vòng", "s")):
        t = np.array([float(r[col]) for r in rows])
        extra = ""
        if len(n) >= 2:
            slope = np.polyfit(np.log10(n), np.log10(t), 1)[0]
            extra = f" (độ dốc ≈ {slope:.2f})"
        ax.loglog(n, t, marker=marker, label=label + extra)
    ref = n * np.log2(n)
    ref = ref / ref[-1] * float(rows[-1]["array_s"])
    ax.loglog(n, ref, "k--", alpha=0.5, label="Tham chiếu n·log n")
    ax.set_xlabel("Số bài hát n")
    ax.set_ylabel("Thời gian (giây, median)")
    ax.set_title("So sánh hiệu năng Merge Sort")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    if show:
        plt.show()
    plt.close(fig)


def plot_heatmap(csv_path, out, show=False):
    rows = _read_columns(csv_path)
    counts = np.array([[int(v) for k, v in r.items() if k.startswith("pos_")] for r in rows])
    n = counts.shape[0]
    plt = _plt(show)
    fig, ax = plt.subplots(figsize=(7, 6))
    im = ax.imshow(counts, cmap="viridis")
    fig.colorbar(im, ax=ax, label="Số lần")
    ax.set_xlabel("Vị trí sau khi xáo")
    ax.set_ylabel("Bài hát")
    ax.set_title("Tần suất bài i rơi vào vị trí j (đều -> màu đồng nhất)")
    if n <= 12:
        for i in range(n):
            for j in range(n):
                ax.text(j, i, counts[i, j], ha="center", va="center", color="w", fontsize=7)
    fig.tight_layout()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    if show:
        plt.show()
    plt.close(fig)


def plot_top_artists(songs_csv, out, k=10, show=False):
    playlist, _ = load_playlist(songs_csv)
    ranked = top_artists(build_from_playlist(playlist), k)
    names = [a for a, _ in ranked][::-1]
    hours = [d / 3600 for _, d in ranked][::-1]
    plt = _plt(show)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(names, hours)
    ax.set_xlabel("Tổng thời lượng (giờ)")
    ax.set_title(f"Top {len(ranked)} nghệ sĩ theo tổng thời lượng")
    fig.tight_layout()
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    if show:
        plt.show()
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("kind", choices=["bench", "heatmap", "artists"])
    p.add_argument("--csv", required=True)
    p.add_argument("--out")
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--show", action="store_true")
    a = p.parse_args()
    out = a.out or f"results/{a.kind}.png"
    try:
        if a.kind == "bench":
            plot_benchmark(a.csv, out, a.show)
        elif a.kind == "heatmap":
            plot_heatmap(a.csv, out, a.show)
        else:
            plot_top_artists(a.csv, out, a.k, a.show)
    except (OSError, CSVError, KeyError, ValueError) as exc:
        raise SystemExit(f"Lỗi: {exc}")
    print(f"Đã lưu {out}")


if __name__ == "__main__":
    main()
