
# Trình phát nhạc và danh sách phát

Dự án xây dựng ứng dụng quản lý danh sách phát (`Playlist`) và trình phát nhạc mô phỏng theo giao diện Spotify, cho phép lưu trữ và thao tác linh hoạt trên danh sách bài hát bằng **danh sách móc nối đôi vòng**, quản lý hàng đợi phát tiếp (**FIFO**) và lịch sử nghe (**LIFO**). Hệ thống đồng thời tích hợp các thuật toán sắp xếp (Merge Sort), tìm kiếm tuần tự, xáo trộn (Fisher–Yates) và thống kê tổng thời lượng theo nghệ sĩ bằng cây tìm kiếm nhị phân (BST), đi kèm bộ thực nghiệm đánh giá hiệu năng và trực quan hóa dữ liệu trên tập dữ liệu lớn.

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

Hiện tại các file mã nguồn và kiểm thử đang nằm tại thư mục gốc của nhánh:

| File | Nhóm chức năng | Mô tả vai trò |
| :--- | :--- | :--- |
| `__init__.py` | Package | Khai báo package cho các module hiện có. |
| `song.py` | Models | Định nghĩa đối tượng/thông tin bài hát. |
| `node.py` | Models | Định nghĩa nút liên kết dùng cho cấu trúc dữ liệu danh sách. |
| `playlist.py` | Core | Quản lý danh sách phát bằng danh sách móc nối đôi vòng. |
| `play_queue.py` | Core | Quản lý hàng đợi phát tiếp theo theo cơ chế FIFO. |
| `history.py` | Core | Quản lý lịch sử bài hát đã phát theo cơ chế LIFO. |
| `player.py` | Core | Điều phối trạng thái và thao tác phát nhạc, chuyển bài, chế độ lặp, con trỏ và sắp xếp/xáo trộn. |
| `test_playlist.py` | Tests | Unit test kiểm thử các thao tác và trạng thái của `Playlist`. |
| `test_player.py` | Tests | Unit test kiểm thử luồng hoạt động của `Player` và các thành phần liên quan. |
| `README.md` | Docs | Tài liệu giới thiệu dự án, phân công và mô tả các module trên nhánh. |

---

## Lưu ý khi gộp nhánh (`merge`) & Phát triển tiếp

- **Đồng bộ cấu trúc thư mục:** Khi gộp vào nhánh chính hoặc hoàn thiện cấu trúc theo thiết kế tổng thể của dự án, các file trên có thể được đưa về đúng các thư mục `models/`, `core/`, `tests/` và cập nhật lại câu lệnh `import` cho đồng bộ với các module khác của nhóm.
- **Chạy kiểm thử cục bộ:** Sử dụng `unittest` hoặc `pytest` tại thư mục chứa mã nguồn để chạy `test_playlist.py` và `test_player.py` sau khi cập nhật hoặc di chuyển file.
