
# Trình phát nhạc và danh sách phát

## Thông tin thành viên
* **Người 1:** Vũ Lê Bảo Nguyên - 257460112015
  * **Nhánh làm việc:** `nguoi-1-cau-truc-du-va-phat-nhac`
  * **Vai trò:** Cấu trúc dữ liệu và phát nhạc (Xây dựng phần lõi Core & Models)
  * **Nhiệm vụ chi tiết:**
    * Xây dựng đối tượng bài hát (`models/song.py`) và nút liên kết (`models/node.py`).
    * Quản lý danh sách phát bằng danh sách móc nối đôi vòng (`core/playlist.py`): thêm, xóa, gộp danh sách, chuyển đổi mảng (`to_array`/`from_array`), mở/đóng vòng và thống kê tổng thời lượng.
    * Xây dựng hàng đợi phát tiếp theo FIFO (`core/play_queue.py`) và lịch sử phát LIFO (`core/history.py`).
    * Xây dựng bộ điều khiển trình phát nhạc (`core/player.py`): điều khiển chuyển bài (`next`, `previous`), 3 chế độ lặp, xử lý nhất quán trạng thái con trỏ (`playing`, `context_pos`) khi Playlist thay đổi và tích hợp API sắp xếp/xáo trộn.
    * Viết Unit Test kiểm thử các thành phần lõi (`tests/test_playlist.py`, `tests/test_player.py`).

## Mô tả dự án
Dự án xây dựng ứng dụng quản lý danh sách phát (Playlist) và trình phát nhạc mô phỏng theo giao diện Spotify, cho phép lưu trữ và thao tác linh hoạt trên danh sách bài hát bằng **danh sách móc nối đôi vòng**, quản lý hàng đợi phát tiếp (FIFO) và lịch sử nghe (LIFO). Hệ thống đồng thời tích hợp các thuật toán sắp xếp (Merge Sort), tìm kiếm tuần tự, xáo trộn (Fisher–Yates) và thống kê tổng thời lượng theo nghệ sĩ bằng cây tìm kiếm nhị phân (BST), đi kèm bộ thực nghiệm đánh giá hiệu năng và trực quan hóa dữ liệu trên tập dữ liệu lớn.
