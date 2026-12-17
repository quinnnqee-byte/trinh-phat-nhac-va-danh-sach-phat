"""Giao diện tkinter (mục 7). Chạy qua main.py.

Với playlist lớn chỉ hiển thị một cửa sổ WINDOW dòng quanh bài đang phát để GUI không bị đơ.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from algorithms.bst import build_from_playlist
from algorithms.searching import linear_search
from algorithms.sorting import merge_sort_list
from algorithms.statistics import top_artists
from integration import IntegratedPlayer as Player
from data.csv_handler import CSVError, load_playlist, songs_to_playlist
from data.generator import generate_songs
from data.validator import validate_song
from integration import shuffle_adapter
from merge_playlist import merge_csv

WINDOW = 200  # số dòng tối đa hiển thị cùng lúc
SORT_CHOICES = {"Tên bài": "name", "Nghệ sĩ": "artist", "Thời lượng": "duration"}
REPEAT_LABEL = {Player.REPEAT_OFF: "Lặp: Tắt", Player.REPEAT_ALL: "Lặp: Tất cả", Player.REPEAT_ONE: "Lặp: 1 bài"}


def fmt_time(seconds):
    return f"{seconds // 60}:{seconds % 60:02d}"


class MusicApp:
    def __init__(self, root, playlist):
        self.root = root
        root.title("Trình phát nhạc - Playlist danh sách đôi vòng")
        root.geometry("1000x600")
        self.player = Player(playlist)
        self._nodes = []
        self._page = 0
        self._total = 0
        self._build_ui()
        self.refresh()

    # ---------- dựng giao diện ----------
    def _build_ui(self):
        top = ttk.Frame(self.root, padding=4)
        top.pack(fill="x")
        for text, cmd in (("Mở CSV", self.open_csv), ("Gộp playlist", self.merge_from_csv),
                          ("Tạo dữ liệu mẫu", self.generate),
                          ("Thêm bài", self.add_song), ("Xóa bài đã chọn", self.remove_selected),
                          ("Thống kê nghệ sĩ", self.show_stats)):
            ttk.Button(top, text=text, command=cmd).pack(side="left", padx=2)
            
        search = ttk.Frame(self.root, padding=(4, 0))
        search.pack(fill="x")
        ttk.Label(search, text="Tìm theo tên:").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(search, textvariable=self.search_var, width=30)
        entry.pack(side="left", padx=4)
        entry.bind("<Return>", lambda _e: self.search())
        ttk.Button(search, text="Tìm", command=self.search).pack(side="left")
        ttk.Button(search, text="Thêm vào hàng đợi", command=self.enqueue_selected).pack(side="left", padx=8)

        body = ttk.Frame(self.root, padding=4)
        body.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(body, columns=("stt", "name", "artist", "dur"), show="headings", selectmode="extended")
        for col, text, width in (("stt", "#", 60), ("name", "Tên bài", 280), ("artist", "Nghệ sĩ", 180), ("dur", "Thời lượng", 80)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="w")
        self.tree.tag_configure("now", background="#c8e6c9")
        self.tree.bind("<Double-1>", lambda _e: self.play_selected())
        scroll = ttk.Scrollbar(body, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")

        side = ttk.Frame(body, padding=(8, 0))
        side.pack(side="left", fill="y")
        ttk.Label(side, text="Hàng đợi (phát tiếp)").pack(anchor="w")
        self.queue_box = tk.Listbox(side, width=34, height=12)
        self.queue_box.pack()
        ttk.Label(side, text="Lịch sử (gần nhất trước)").pack(anchor="w", pady=(8, 0))
        self.history_box = tk.Listbox(side, width=34, height=12)
        self.history_box.pack()

        ctrl = ttk.Frame(self.root, padding=4)
        ctrl.pack(fill="x")
        ttk.Button(ctrl, text="⏮ Trước", command=self.prev).pack(side="left", padx=2)
        ttk.Button(ctrl, text="⏭ Sau", command=lambda: self.next(False)).pack(side="left", padx=2)
        ttk.Button(ctrl, text="Hết bài (tự chuyển)", command=lambda: self.next(True)).pack(side="left", padx=2)
        self.repeat_btn = ttk.Button(ctrl, command=self.cycle_repeat)
        self.repeat_btn.pack(side="left", padx=2)
        ttk.Button(ctrl, text="🔀 Xáo trộn", command=self.shuffle).pack(side="left", padx=2)
        self.sort_var = tk.StringVar(value="Tên bài")
        ttk.Combobox(ctrl, textvariable=self.sort_var, values=list(SORT_CHOICES), width=12, state="readonly").pack(side="left", padx=(12, 2))
        ttk.Button(ctrl, text="Sắp xếp", command=self.sort).pack(side="left")

        nav = ttk.Frame(self.root, padding=4)
        nav.pack(fill="x")
        ttk.Button(nav, text="Trang trước", command=lambda: self.change_page(-1)).pack(side="left")
        ttk.Button(nav, text="Trang sau", command=lambda: self.change_page(1)).pack(side="left")
        self.now_var = tk.StringVar()
        self.info_var = tk.StringVar()
        ttk.Label(self.root, textvariable=self.now_var, font=("TkDefaultFont", 11, "bold"), padding=(6, 2)).pack(anchor="w")
        ttk.Label(self.root, textvariable=self.info_var, padding=(6, 0, 6, 6)).pack(anchor="w")

    # ---------- hiển thị ----------
    def change_page(self, delta):
        self._page = max(0, min(self._page + delta, max(0, (len(self._nodes)-1)//WINDOW)))
        self.refresh(follow=False, rebuild=False)

    def refresh(self, focus=None, follow=True, rebuild=True):
        pl, pr = self.player.playlist, self.player
        if rebuild:
            self._nodes = pl.to_array()
            self._total = pl.total_duration()
            self._index = {id(node): i for i, node in enumerate(self._nodes)}
        self.tree.delete(*self.tree.get_children())

        target = focus or pr.playing
        idx = self._index.get(id(target), -1)
        if follow and idx >= 0:
            self._page = idx // WINDOW
        self._page = min(self._page, max(0, (len(self._nodes)-1)//WINDOW))
        start = self._page * WINDOW
        end = min(len(self._nodes), start + WINDOW)
        for i in range(start, end):
            node = self._nodes[i]
            tags = ("now",) if node is pr.playing else ()
            self.tree.insert("", "end", iid=str(i), tags=tags,
                             values=(i + 1, node.song.name, node.song.artist, fmt_time(node.song.duration)))
        if idx >= 0 and start <= idx < end:
            self.tree.see(str(idx))

        self.queue_box.delete(0, "end")
        for n in pr.queue.to_list():
            self.queue_box.insert("end", f"{n.song.name} - {n.song.artist}")
        self.history_box.delete(0, "end")
        for n in pr.history.get_history():
            self.history_box.insert("end", f"{n.song.name} - {n.song.artist}")

        playing = pr.playing
        self.now_var.set(f"▶ {playing.song.name} - {playing.song.artist}" if playing else "■ Không có bài đang phát")
        self.repeat_btn.configure(text=REPEAT_LABEL[pr.repeat_mode])
        shown = f"Hiển thị {start + 1}-{end}/{pl.size}" if pl.size else "Playlist trống"
        self.info_var.set(f"{shown}   |   Tổng thời lượng: {fmt_time(self._total)}   |   Hàng đợi: {pr.queue.size}   |   Lịch sử: {pr.history.size}")

    def _selected_nodes(self):
        return [self._nodes[int(i)] for i in self.tree.selection()]

    def _set_playlist(self, playlist):
        self.player = Player(playlist)
        self.refresh()

    # ---------- dữ liệu ----------
    def open_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Tất cả", "*.*")])
        if not path:
            return
        try:
            playlist, errors = load_playlist(path)
        except CSVError as exc:
            messagebox.showerror("Lỗi đọc file", str(exc))
            return
        self._set_playlist(playlist)
        if errors:
            more = f"\n... và {len(errors) - 10} lỗi khác" if len(errors) > 10 else ""
            messagebox.showwarning("Có dòng bị bỏ qua", "\n".join(errors[:10]) + more)

    def merge_from_csv(self):

        """Gộp playlist B (file CSV) vào cuối playlist hiện tại, giữ nguyên hàng đợi và lịch sử."""

        path = filedialog.askopenfilename(title="Chọn playlist B để gộp vào playlist hiện tại",

                                          filetypes=[("CSV", "*.csv"), ("Tất cả", "*.*")])

        if not path:

            return

        try:

            added, skipped, errors = merge_csv(self.player, path)

        except CSVError as exc:

            messagebox.showerror("Lỗi đọc file", str(exc))

            return

        self.refresh(follow=False)

        msg = f"Đã thêm {added} bài vào cuối playlist.\nBỏ qua {skipped} bài trùng."

        if errors:

            msg += f"\n{len(errors)} dòng lỗi bị bỏ qua:\n" + "\n".join(errors[:5])

        messagebox.showinfo("Gộp playlist", msg)

    def generate(self):
        n = simpledialog.askinteger("Dữ liệu mẫu", "Số bài hát (1 - 100000):", minvalue=1, maxvalue=100000, parent=self.root)
        if n:
            self._set_playlist(songs_to_playlist(generate_songs(n)))

    def add_song(self):
        name = simpledialog.askstring("Thêm bài", "Tên bài hát:", parent=self.root)
        if name is None:
            return
        artist = simpledialog.askstring("Thêm bài", "Nghệ sĩ:", parent=self.root)
        if artist is None:
            return
        duration = simpledialog.askstring("Thêm bài", "Thời lượng (giây hoặc mm:ss):", parent=self.root)
        if duration is None:
            return
        song, err = validate_song(name, artist, duration)
        if err:
            messagebox.showerror("Dữ liệu không hợp lệ", err)
            return
        self.player.add_song(song)
        self.refresh()

    def remove_selected(self):
        nodes = self._selected_nodes()
        if not nodes:
            return
        for node in nodes:
            self.player.remove_song(node)
             # Lớp IntegratedPlayer đã xử lý lịch sử.
        self.refresh()

    # ---------- phát nhạc ----------
    def play_selected(self):
        nodes = self._selected_nodes()
        if not nodes:
            return
        pr, node = self.player, nodes[0]
        if pr.playing is not None and pr.playing is not node:
            pr.history.push(pr.playing)
        pr.playing = node
        pr.context_pos = node
        pr._context_shifted = False
        self.refresh()

    def next(self, auto):
        self.player.next(auto=auto)
        self.refresh(rebuild=False)

    def prev(self):
        self.player.previous()
        self.refresh(rebuild=False)

    def cycle_repeat(self):
        self.player.cycle_repeat()
        self.refresh(rebuild=False)

    def enqueue_selected(self):
        for node in self._selected_nodes():
            self.player.add_to_queue(node)
        self.refresh(follow=False, rebuild=False)

    # ---------- thuật toán ----------
    def shuffle(self):
        self.player.shuffle(shuffle_adapter)
        self.refresh()

    def sort(self):
        self.player.sort(merge_sort_list, SORT_CHOICES[self.sort_var.get()])
        self.refresh()

    def search(self):
        found = linear_search(self.player.playlist, self.search_var.get())
        if not found:
            messagebox.showinfo("Tìm kiếm", "Không tìm thấy bài nào.")
            return
        self.refresh(focus=found[0])
        shown = {id(n): str(i) for i, n in enumerate(self._nodes)}
        iids = [shown[id(n)] for n in found if id(n) in shown and self.tree.exists(shown[id(n)])]
        self.tree.selection_set(iids)
        self.info_var.set(f"Tìm thấy {len(found)} bài (đã chọn {len(iids)} bài trong vùng đang hiển thị)")

    def show_stats(self):
        if self.player.playlist.is_empty():
            messagebox.showinfo("Thống kê", "Playlist trống.")
            return
        ranked = top_artists(build_from_playlist(self.player.playlist), 10)
        lines = [f"{i}. {a}: {fmt_time(d)} ({d} giây)" for i, (a, d) in enumerate(ranked, 1)]
        messagebox.showinfo("Top 10 nghệ sĩ theo tổng thời lượng", "\n".join(lines))


def run(playlist):
    root = tk.Tk()
    MusicApp(root, playlist)
    root.mainloop()

