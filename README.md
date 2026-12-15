# Trình phát nhạc mô phỏng (Playlist danh sách đôi vòng)

Dự án cài đặt trình phát nhạc bằng các cấu trúc dữ liệu tự viết: danh sách liên kết đôi vòng
(Playlist), hàng đợi (PlayQueue), ngăn xếp (History), cây BST theo nghệ sĩ; cùng Merge Sort,
Fisher-Yates và tìm kiếm tuyến tính.

## Cấu trúc thư mục

```
models/       Song, Node
core/         playlist.py, player.py, play_queue.py, history.py
algorithms/   sorting.py, searching.py, shuffle.py, bst.py, statistics.py
data/         validator.py, generator.py, csv_handler.py
experiments/  benchmark.py, shuffle_frequency.py, visualization.py
gui/          app.py (tkinter)
tests/        test_integration.py
integration.py  adapter nối Player.shuffle với shuffle_playlist
main.py       điểm khởi chạy
results/      CSV và ảnh PNG sinh ra khi chạy thực nghiệm
```

## Cài đặt

Yêu cầu Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Chạy chương trình

Luôn chạy **từ thư mục gốc của dự án**.

```bash
python main.py                              # GUI, 30 bài ngẫu nhiên
python main.py --csv results/songs.csv      # nạp từ file CSV
python main.py --generate 500 --seed 7      # sinh 500 bài
python main.py --cli                        # menu dòng lệnh (không cần tkinter)
```

### Định dạng CSV

UTF-8 (có hoặc không BOM), dòng đầu là tiêu đề:

```csv
name,artist,duration
Nơi Này Có Anh,Sơn Tùng M-TP,260
Lạc Trôi,Sơn Tùng M-TP,3:52
```

`duration` là số giây hoặc `mm:ss`. Dòng sai sẽ bị bỏ qua và báo lỗi, không làm dừng cả file.

## Thực nghiệm

```bash
python -m data.generator --n 1000 --seed 42 --out results/songs.csv
python -m experiments.benchmark --sizes 1000 10000 100000 --repeats 5
python -m experiments.shuffle_frequency --n 10 --trials 20000 --naive
python -m experiments.visualization bench   --csv results/benchmark.csv
python -m experiments.visualization heatmap --csv results/shuffle_counts.csv
python -m experiments.visualization artists --csv results/songs.csv --k 10
```

- `benchmark`: median của nhiều lần chạy, mỗi lần dùng bản sao dữ liệu mới.
- `shuffle_frequency`: đếm bài i rơi vào vị trí j, kiểm định chi-bình phương (p > 0.01: chưa đủ bằng chứng bác bỏ phân bố đều).
  `--naive` chạy thêm thuật toán xáo sai để so sánh.

## Kiểm thử

```bash
python -m unittest discover -s tests -t . -v
```

## Lưu ý đã biết trong code của nhóm

1. `Player.remove_song` chưa gọi `self.history.remove(node)`. P3 dùng IntegratedPlayer trong integration.py để xử lý lịch sử, không sửa mã nhóm.
2. `Player.shuffle` gọi `shuffle_func(..., current_node=...)` nhưng `shuffle_playlist` nhận `playing`.
   Dùng `integration.shuffle_adapter` (hoặc đổi tên tham số cho khớp).
3. `get_search_function` ném `ValueError(...)` không có nội dung thông báo.

## Bản P3 cải tiến

GUI có phân trang 200 dòng và cache danh sách khi chuyển bài. Đây là mô phỏng trạng thái phát, không phát âm thanh. Previous giữ nguyên quy tắc context của Player gốc. Kiểm định Shuffle dùng xấp xỉ, không chứng minh mọi hoán vị đồng xác suất. Benchmark đo riêng thuật toán, không tính dựng playlist.
