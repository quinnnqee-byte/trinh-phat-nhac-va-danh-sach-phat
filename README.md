# Trình phát nhạc và danh sách phát

Dự án xây dựng ứng dụng quản lý danh sách phát (`Playlist`) và trình phát nhạc mô phỏng theo giao diện Spotify, cho phép lưu trữ và thao tác linh hoạt trên danh sách bài hát bằng **danh sách móc nối đôi vòng**, quản lý hàng đợi phát tiếp (**FIFO**) và lịch sử nghe (**LIFO**). Hệ thống tổng thể hướng tới tích hợp các thuật toán sắp xếp, tìm kiếm, xáo trộn và thống kê theo nghệ sĩ, đi kèm kiểm thử và đánh giá hiệu năng.

---

## Thông tin thành viên & Phân công nhánh

- **Người 1:** Vũ Lê Bảo Nguyên – `257460112015`
- **Nhánh làm việc:** `nguoi-1-cau-truc-du-va-phat-nhac`
- **Vai trò:** Cấu trúc dữ liệu và phát nhạc (Xây dựng phần lõi Core & Models)
- **Nhiệm vụ chi tiết:**
  - Xây dựng đối tượng bài hát (`song.py`) và nút liên kết (`node.py`).
  - Quản lý danh sách phát bằng danh sách móc nối đôi vòng (`playlist.py`): thêm, xóa, gộp danh sách, chuyển đổi mảng (`to_array` / `from_array`), mở/đóng vòng và thống kê tổng thời lượng.
  - Xây dựng hàng đợi phát tiếp theo FIFO (`play_queue.py`) và lịch sử phát LIFO (`history.py`).
  - Xây dựng bộ điều khiển trình phát nhạc (`player.py`): điều khiển chuyển bài (`next`, `previous`), 3 chế độ lặp, xử lý nhất quán trạng thái con trỏ (`playing`, `context_pos`) khi `Playlist` thay đổi và tích hợp API sắp xếp/xáo trộn.
  - Viết Unit Test kiểm thử các thành phần lõi (`test_playlist.py`, `test_player.py`).

---

## Các file hiện có trên nhánh `nguoi-1-cau-truc-du-va-phat-nhac`

Các file mã nguồn và kiểm thử trên nhánh đã được sắp xếp theo cấu trúc thư mục:

| File | Nhóm chức năng | Mô tả vai trò |
| :--- | :--- | :--- |
| `__init__.py` | Package | Khai báo package cho các module hiện có. |
| `models/song.py` | Models | Định nghĩa đối tượng/thông tin bài hát. |
| `models/node.py` | Models | Định nghĩa nút liên kết dùng cho cấu trúc dữ liệu danh sách. |
| `core/playlist.py` | Core | Quản lý danh sách phát bằng danh sách móc nối đôi vòng. |
| `core/play_queue.py` | Core | Quản lý hàng đợi phát tiếp theo theo cơ chế FIFO. |
| `core/history.py` | Core | Quản lý lịch sử bài hát đã phát theo cơ chế LIFO. |
| `core/player.py` | Core | Điều phối trạng thái và thao tác phát nhạc, chuyển bài, chế độ lặp, con trỏ và sắp xếp/xáo trộn. |
| `tests/test_playlist.py` | Tests | Unit test kiểm thử các thao tác và trạng thái của `Playlist`. |
| `tests/test_player.py` | Tests | Unit test kiểm thử luồng hoạt động của `Player` và các thành phần liên quan. |
| `README.md` | Docs | Tài liệu giới thiệu dự án, phân công và mô tả các module trên nhánh. |

---

## Chạy kiểm thử & Lưu ý khi gộp nhánh (`merge`)

- **Chạy unit test:**
  ```bash
  python -m unittest discover -s tests
