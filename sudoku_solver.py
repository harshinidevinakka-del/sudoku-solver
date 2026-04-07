"""Tkinter Sudoku application with hints, notes, stats, and puzzle generation."""

from __future__ import annotations

import json
import os
import threading
import time
import tkinter as tk
from dataclasses import dataclass
from random import choice
from tkinter import font as tkfont

from engine import BUILTIN_PUZZLES, analyze_difficulty, copy_board, generate_puzzle_with_metadata, is_complete_and_valid, is_valid, solve_board, solved_copy

SAVE_FILE = os.path.join(os.path.dirname(__file__), "stats.json")
DEFAULT_STATS = {"streak": 0, "best_times": {}, "total_solved": 0, "total_auto": 0}
APP_NAME = "Sudoku Solver"
APP_VERSION = "1.1.0"


def normalize_stats(data: dict | None) -> dict:
    stats = DEFAULT_STATS.copy()
    if isinstance(data, dict):
        stats.update({key: data.get(key, value) for key, value in DEFAULT_STATS.items()})
    return stats


def load_stats(path: str = SAVE_FILE) -> tuple[dict, str | None]:
    if not os.path.exists(path):
        return DEFAULT_STATS.copy(), None
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        return DEFAULT_STATS.copy(), f"Stats reset: {exc}"
    return normalize_stats(data), None


def save_stats(stats: dict, path: str = SAVE_FILE) -> str | None:
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(stats, handle, indent=2)
    except OSError as exc:
        return f"Failed to save stats: {exc}"
    return None


def copy_notes(notes: list[list[set[int]]]) -> list[list[set[int]]]:
    return [[set(cell) for cell in row] for row in notes]


@dataclass
class GameSnapshot:
    board: list[list[int]]
    notes: list[list[set[int]]]
    selection: tuple[int, int] | None
    move_count: int
    hint_count: int
    elapsed: int


C = {
    "bg": "#0D0D0F",
    "surface": "#141418",
    "surface2": "#1A1A20",
    "border": "#2A2A35",
    "border2": "#3A3A48",
    "cell_empty": "#181A21",
    "cell_given": "#101117",
    "cell_sel": "#123C66",
    "cell_related": "#232733",
    "cell_samenum": "#163B52",
    "cell_hint": "#3A2D08",
    "cell_error": "#3A1218",
    "txt_given": "#FFFFFF",
    "txt_solved": "#7DE3FF",
    "txt_error": "#FF4466",
    "txt_muted": "#A3A7B5",
    "accent": "#00D4FF",
    "accent2": "#FF6B35",
    "gold": "#FFD700",
    "green": "#00FF88",
    "red": "#FF4466",
    "purple": "#A855F7",
}


class SudokuApp:
    CELL = 60

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.configure(bg=C["bg"])
        self.root.resizable(True, True)
        self.CELL = self._compute_cell_size()

        self.board = [[0] * 9 for _ in range(9)]
        self.given = [[False] * 9 for _ in range(9)]
        self.solution = [[0] * 9 for _ in range(9)]
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.undo_stack: list[GameSnapshot] = []
        self.redo_stack: list[GameSnapshot] = []
        self.sel: tuple[int, int] | None = None
        self.note_mode = False
        self.solving = False
        self.generating = False
        self.elapsed = 0
        self._timer_id: str | None = None
        self._running = False
        self.move_count = 0
        self.hint_count = 0
        self.current_diff = "Easy"
        self.current_analysis = analyze_difficulty(self.board)
        self.last_hint_cell: tuple[int, int] | None = None
        self.assisted_run = False
        self.completed = False
        self.stats, self.stats_warning = load_stats()

        self._fonts()
        self._build()
        self._fit_window_to_content()
        self.load_builtin("Easy")
        if self.stats_warning:
            self.set_status(self.stats_warning, C["accent2"])

    def _fonts(self) -> None:
        self.fnt_title = tkfont.Font(family="Segoe UI", size=20, weight="bold")
        self.fnt_cell = tkfont.Font(family="Segoe UI", size=24, weight="bold")
        self.fnt_note = tkfont.Font(family="Segoe UI", size=7)
        self.fnt_btn = tkfont.Font(family="Segoe UI", size=9, weight="bold")
        self.fnt_stat = tkfont.Font(family="Segoe UI", size=10)
        self.fnt_timer = tkfont.Font(family="Consolas", size=20, weight="bold")
        self.fnt_numpad = tkfont.Font(family="Segoe UI", size=14, weight="bold")
        self.fnt_tag = tkfont.Font(family="Segoe UI", size=8, weight="bold")
        self.fnt_diff = tkfont.Font(family="Segoe UI", size=9, weight="bold")
        self.fnt_streak = tkfont.Font(family="Consolas", size=13, weight="bold")

    def _compute_cell_size(self) -> int:
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        max_from_width = max(44, min(60, (screen_w - 180) // 9))
        max_from_height = max(44, min(60, (screen_h - 340) // 9))
        return max(44, min(60, max_from_width, max_from_height))

    def _fit_window_to_content(self) -> None:
        self.root.update_idletasks()
        req_width = self.root.winfo_reqwidth()
        req_height = self.root.winfo_reqheight()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = min(req_width, max(640, screen_w - 80))
        height = min(req_height, max(720, screen_h - 80))
        x = max(20, (screen_w - width) // 2)
        y = max(20, (screen_h - height) // 2)
        self.root.minsize(min(req_width, width), min(req_height, height))
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _build(self) -> None:
        header = tk.Frame(self.root, bg=C["surface"])
        header.pack(fill="x")
        tk.Frame(header, bg=C["accent"], height=3).pack(fill="x")

        h_inner = tk.Frame(header, bg=C["surface"], padx=18, pady=11)
        h_inner.pack(fill="x")

        left_h = tk.Frame(h_inner, bg=C["surface"])
        left_h.pack(side="left")
        icon = tk.Frame(left_h, bg=C["accent"], width=34, height=34)
        icon.pack(side="left", padx=(0, 10))
        icon.pack_propagate(False)
        tk.Label(icon, text="#", font=tkfont.Font(family="Consolas", size=17, weight="bold"), bg=C["accent"], fg=C["bg"]).place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(left_h, text="Sudoku Solver", font=self.fnt_title, bg=C["surface"], fg="#FFFFFF").pack(side="left")

        right_h = tk.Frame(h_inner, bg=C["surface"])
        right_h.pack(side="right")
        streak_box = tk.Frame(right_h, bg=C["surface2"], padx=12, pady=5, highlightbackground=C["purple"], highlightthickness=1)
        streak_box.pack(side="right", padx=(6, 0))
        tk.Label(streak_box, text="STREAK", font=self.fnt_tag, bg=C["surface2"], fg=C["purple"]).pack()
        self.lbl_streak = tk.Label(streak_box, text=str(self.stats["streak"]), font=self.fnt_streak, bg=C["surface2"], fg=C["purple"])
        self.lbl_streak.pack()

        timer_box = tk.Frame(right_h, bg=C["surface2"], padx=12, pady=5, highlightbackground=C["border2"], highlightthickness=1)
        timer_box.pack(side="right", padx=4)
        tk.Label(timer_box, text="TIME", font=self.fnt_tag, bg=C["surface2"], fg=C["txt_muted"]).pack()
        self.lbl_timer = tk.Label(timer_box, text="00:00", font=self.fnt_timer, bg=C["surface2"], fg=C["accent"])
        self.lbl_timer.pack()

        for label, value, attr, color in [("MOVES", "0", "lbl_moves", C["gold"]), ("HINTS", "0", "lbl_hints", C["accent2"])]:
            is_hint_box = label == "HINTS"
            box = tk.Frame(
                right_h,
                bg=C["surface2"],
                padx=10,
                pady=5,
                highlightbackground=C["accent2"] if is_hint_box else C["border"],
                highlightthickness=1,
                cursor="hand2" if is_hint_box else "",
            )
            box.pack(side="right", padx=3)
            title_text = "HINTS\nCLICK FOR HELP" if is_hint_box else label
            title = tk.Label(box, text=title_text, justify="center", font=self.fnt_tag, bg=C["surface2"], fg=C["accent2"] if is_hint_box else C["txt_muted"], cursor="hand2" if is_hint_box else "")
            title.pack()
            lbl = tk.Label(box, text=value, font=tkfont.Font(family="Consolas", size=13, weight="bold"), bg=C["surface2"], fg=color)
            lbl.pack()
            setattr(self, attr, lbl)
            if is_hint_box:
                for widget in (box, title, lbl):
                    widget.bind("<Button-1>", lambda _event: self.give_hint())
                    widget.bind("<Enter>", lambda _event, frame=box, heading=title, value_lbl=lbl: self._set_hint_box_hover(frame, heading, value_lbl, True))
                    widget.bind("<Leave>", lambda _event, frame=box, heading=title, value_lbl=lbl: self._set_hint_box_hover(frame, heading, value_lbl, False))

        body = tk.Frame(self.root, bg=C["bg"], padx=18, pady=14)
        body.pack()
        diff_row = tk.Frame(body, bg=C["bg"])
        diff_row.pack(fill="x", pady=(0, 10))
        tk.Label(diff_row, text="DIFFICULTY", font=self.fnt_tag, bg=C["bg"], fg=C["txt_muted"]).pack(side="left", padx=(0, 8))

        self.diff_btns: dict[str, tuple[tk.Label, str, str]] = {}
        diff_colors = {"Easy": ("#00FF88", "#001A0D"), "Medium": ("#FFD700", "#1A1400"), "Hard": ("#FF6B35", "#1A0A00"), "Expert": ("#FF4466", "#1A0010")}
        for difficulty, (accent, bg2) in diff_colors.items():
            btn = tk.Label(diff_row, text=difficulty, font=self.fnt_diff, bg=C["surface2"], fg=C["txt_muted"], padx=12, pady=4, cursor="hand2", highlightbackground=C["border"], highlightthickness=1)
            btn.pack(side="left", padx=2)
            btn.bind("<Button-1>", lambda _event, diff=difficulty: self.load_builtin(diff))
            btn.bind("<Enter>", lambda _event, button=btn, a=accent: button.config(fg=a))
            btn.bind("<Leave>", lambda _event, button=btn, diff=difficulty: self._reset_diff_btn(button, diff))
            self.diff_btns[difficulty] = (btn, accent, bg2)

        self.gen_btn = tk.Label(diff_row, text="GENERATE", font=self.fnt_diff, bg=C["surface2"], fg=C["purple"], padx=12, pady=4, cursor="hand2", highlightbackground=C["purple"], highlightthickness=1)
        self.gen_btn.pack(side="left", padx=(10, 0))
        self.gen_btn.bind("<Button-1>", lambda _event: self.generate_new())

        board_outer = tk.Frame(body, bg=C["accent"], padx=2, pady=2)
        board_outer.pack()
        board_mid = tk.Frame(board_outer, bg=C["bg"], padx=1, pady=1)
        board_mid.pack()
        cv_size = self.CELL * 9 + 4
        self.cv = tk.Canvas(board_mid, width=cv_size, height=cv_size, bg=C["bg"], highlightthickness=0)
        self.cv.pack()
        self.cv.bind("<Button-1>", self._canvas_click)
        self._cell_items: dict[tuple[int, int], tuple[int, tk.Label, list[int]]] = {}
        self._draw_grid()

        prog_frame = tk.Frame(body, bg=C["surface2"], height=6, highlightbackground=C["border"], highlightthickness=1)
        prog_frame.pack(fill="x", pady=(8, 0))
        prog_frame.pack_propagate(False)
        self.progress_bar = tk.Frame(prog_frame, bg=C["accent"], height=6)
        self.progress_bar.place(x=0, y=0, relheight=1, width=0)
        self.prog_container = prog_frame

        prog_label_row = tk.Frame(body, bg=C["bg"])
        prog_label_row.pack(fill="x", pady=(2, 6))
        tk.Label(prog_label_row, text="PROGRESS", font=self.fnt_tag, bg=C["bg"], fg=C["txt_muted"]).pack(side="left")
        self.lbl_progress = tk.Label(prog_label_row, text="0 / 81", font=self.fnt_tag, bg=C["bg"], fg=C["accent"])
        self.lbl_progress.pack(side="right")

        diff_info_row = tk.Frame(body, bg=C["bg"])
        diff_info_row.pack(fill="x", pady=(0, 6))
        tk.Label(diff_info_row, text="ESTIMATE", font=self.fnt_tag, bg=C["bg"], fg=C["txt_muted"]).pack(side="left")
        self.lbl_estimate = tk.Label(diff_info_row, text="Easy | score 0", font=self.fnt_tag, bg=C["bg"], fg=C["accent2"])
        self.lbl_estimate.pack(side="right")

        np_frame = tk.Frame(body, bg=C["bg"], pady=8)
        np_frame.pack()
        for num in range(1, 10):
            btn = tk.Label(np_frame, text=str(num), font=self.fnt_numpad, width=3, bg=C["surface2"], fg=C["txt_given"], pady=7, cursor="hand2", highlightbackground=C["border"], highlightthickness=1)
            btn.grid(row=0, column=num - 1, padx=2)
            btn.bind("<Button-1>", lambda _event, value=num: self.enter_num(value))
            btn.bind("<Enter>", lambda _event, button=btn: button.config(bg=C["cell_sel"], fg=C["accent"]))
            btn.bind("<Leave>", lambda _event, button=btn: button.config(bg=C["surface2"], fg=C["txt_given"]))

        erase_btn = tk.Label(np_frame, text="DEL", font=self.fnt_numpad, width=3, bg=C["surface2"], fg=C["txt_muted"], pady=7, cursor="hand2", highlightbackground=C["border"], highlightthickness=1)
        erase_btn.grid(row=0, column=9, padx=2)
        erase_btn.bind("<Button-1>", lambda _event: self.enter_num(0))
        erase_btn.bind("<Enter>", lambda _event: erase_btn.config(bg=C["cell_error"], fg=C["red"]))
        erase_btn.bind("<Leave>", lambda _event: erase_btn.config(bg=C["surface2"], fg=C["txt_muted"]))

        mid_row = tk.Frame(body, bg=C["bg"])
        mid_row.pack(fill="x", pady=(0, 8))
        self.note_toggle = tk.Label(mid_row, text="NOTES: OFF", font=self.fnt_tag, bg=C["surface2"], fg=C["txt_muted"], padx=10, pady=6, cursor="hand2", highlightbackground=C["border"], highlightthickness=1)
        self.note_toggle.pack(side="left", padx=(0, 6))
        self.note_toggle.bind("<Button-1>", self._toggle_note_mode)
        self.status_var = tk.StringVar(value="  Select a difficulty to begin.")
        self.status_bar = tk.Label(mid_row, textvariable=self.status_var, font=self.fnt_stat, bg=C["surface2"], fg=C["txt_muted"], anchor="w", pady=6, padx=10, highlightbackground=C["border"], highlightthickness=1)
        self.status_bar.pack(side="left", fill="x", expand=True)

        btn_row1 = tk.Frame(body, bg=C["bg"])
        btn_row1.pack(fill="x", pady=(0, 4))
        for text, cmd, bg, fg in [("Solve", self.solve_puzzle, C["accent"], C["bg"]), ("Validate", self.validate_puzzle, C["surface2"], C["green"]), ("Hint", self.give_hint, C["surface2"], C["gold"])]:
            tk.Button(btn_row1, text=text, font=self.fnt_btn, bg=bg, fg=fg, pady=10, cursor="hand2", relief="flat", bd=0, activebackground=bg, activeforeground=fg, command=cmd).pack(side="left", fill="x", expand=True, padx=2)

        btn_row2 = tk.Frame(body, bg=C["bg"])
        btn_row2.pack(fill="x")
        for text, cmd, bg, fg in [("Undo", self.undo, C["surface2"], C["accent"]), ("Redo", self.redo, C["surface2"], C["accent"]), ("New", self._new_same_diff, C["surface2"], C["accent2"]), ("Clear", self.clear_board, C["surface2"], C["red"])]:
            tk.Button(btn_row2, text=text, font=self.fnt_btn, bg=bg, fg=fg, pady=10, cursor="hand2", relief="flat", bd=0, activebackground=bg, activeforeground=fg, command=cmd).pack(side="left", fill="x", expand=True, padx=2)

        self.root.bind("<Key>", self._on_key)
        self.root.bind("<Control-z>", lambda _event: self.undo())
        self.root.bind("<Control-y>", lambda _event: self.redo())
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.focus_set()

    def _draw_grid(self) -> None:
        size = self.CELL
        for row in range(9):
            for col in range(9):
                x1, y1 = col * size + 2, row * size + 2
                x2, y2 = x1 + size, y1 + size
                rect = self.cv.create_rectangle(x1, y1, x2, y2, fill=C["cell_empty"], outline="")
                num_label = tk.Label(self.cv, text="", font=self.fnt_cell, fg=C["txt_given"], bg=C["cell_empty"], bd=0, padx=0, pady=0)
                self.cv.create_window(x1 + size // 2, y1 + size // 2, window=num_label)
                num_label.bind("<Button-1>", lambda _event, r=row, c=col: self._select_cell(r, c))
                notes = []
                for note_row in range(3):
                    for note_col in range(3):
                        nx = x1 + note_col * (size // 3) + size // 6
                        ny = y1 + note_row * (size // 3) + size // 6
                        notes.append(self.cv.create_text(nx, ny, text="", font=self.fnt_note, fill=C["txt_muted"]))
                self._cell_items[(row, col)] = (rect, num_label, notes)

        for idx in range(10):
            thick = idx % 3 == 0
            width = 2 if thick else 0.5
            color = C["accent"] if thick else C["border2"]
            x = idx * size + 2
            y = idx * size + 2
            self.cv.create_line(x, 2, x, 9 * size + 2, fill=color, width=width)
            self.cv.create_line(2, y, 9 * size + 2, y, fill=color, width=width)

    def render(self) -> None:
        selected_value = self.board[self.sel[0]][self.sel[1]] if self.sel else 0
        filled = 0
        for row in range(9):
            for col in range(9):
                rect, num_label, note_ids = self._cell_items[(row, col)]
                value = self.board[row][col]
                if value:
                    filled += 1

                is_selected = self.sel == (row, col)
                is_given = self.given[row][col]
                same_box = self.sel and (self.sel[0] // 3 == row // 3 and self.sel[1] // 3 == col // 3)
                same_axis = self.sel and (self.sel[0] == row or self.sel[1] == col)
                same_number = selected_value and value == selected_value and not is_selected
                is_error = value and not is_given and not is_valid(self.board, row, col, value)
                is_hint = self.last_hint_cell == (row, col)

                if is_selected:
                    bg = C["cell_sel"]
                elif is_error:
                    bg = C["cell_error"]
                elif is_hint:
                    bg = C["cell_hint"]
                elif same_number:
                    bg = C["cell_samenum"]
                elif same_axis or same_box:
                    bg = C["cell_related"]
                elif is_given:
                    bg = C["cell_given"]
                else:
                    bg = C["cell_empty"]
                self.cv.itemconfig(rect, fill=bg)
                num_label.config(bg=bg)

                if value:
                    fg = C["txt_given"] if is_given else C["txt_error"] if is_error else C["accent"] if is_selected else C["txt_solved"]
                    num_label.config(text=str(value), fg=fg)
                else:
                    num_label.config(text="")

                notes = self.notes[row][col]
                for idx, note_id in enumerate(note_ids, start=1):
                    self.cv.itemconfig(note_id, text=str(idx) if idx in notes else "", fill=C["accent2"] if is_selected else C["txt_muted"])

        pct = filled / 81
        width = int(self.prog_container.winfo_width() * pct)
        self.progress_bar.place(x=0, y=0, relheight=1, width=max(0, width))
        self.progress_bar.config(bg=C["green"] if pct == 1.0 else C["accent"])
        self.lbl_progress.config(text=f"{filled} / 81")

    def _make_snapshot(self) -> GameSnapshot:
        return GameSnapshot(
            board=copy_board(self.board),
            notes=copy_notes(self.notes),
            selection=self.sel,
            move_count=self.move_count,
            hint_count=self.hint_count,
            elapsed=self.elapsed,
        )

    def _restore_snapshot(self, snapshot: GameSnapshot) -> None:
        self.board = copy_board(snapshot.board)
        self.notes = copy_notes(snapshot.notes)
        self.sel = snapshot.selection
        self.last_hint_cell = None
        self.move_count = snapshot.move_count
        self.hint_count = snapshot.hint_count
        self.elapsed = snapshot.elapsed
        self._update_counters()
        self.current_analysis = analyze_difficulty(self.board)
        self._refresh_analysis_label()
        self._refresh_timer_label()
        self.render()

    def _push_undo(self) -> None:
        self.undo_stack.append(self._make_snapshot())
        self.redo_stack.clear()

    def _update_counters(self) -> None:
        self.lbl_moves.config(text=str(self.move_count))
        self.lbl_hints.config(text=str(self.hint_count))

    def _refresh_analysis_label(self) -> None:
        label = self.current_analysis.get("label", self.current_diff)
        score = self.current_analysis.get("score", 0)
        self.lbl_estimate.config(text=f"{label} | score {score}")

    def _refresh_timer_label(self) -> None:
        minutes, seconds = divmod(self.elapsed, 60)
        color = C["red"] if self.elapsed > 600 else C["gold"] if self.elapsed > 300 else C["accent"]
        self.lbl_timer.config(text=f"{minutes:02d}:{seconds:02d}", fg=color)

    def _set_hint_box_hover(self, box: tk.Widget, title: tk.Widget, value_label: tk.Widget, hovered: bool) -> None:
        bg = C["cell_hint"] if hovered else C["surface2"]
        value_fg = C["gold"] if hovered else C["accent2"]
        box.config(bg=bg)
        title.config(bg=bg, fg=C["gold"] if hovered else C["accent2"])
        value_label.config(bg=bg, fg=value_fg)

    def _canvas_click(self, event: tk.Event) -> None:
        if self.solving or self.generating or self.completed:
            return
        col = (event.x - 2) // self.CELL
        row = (event.y - 2) // self.CELL
        if 0 <= row < 9 and 0 <= col < 9:
            self._select_cell(row, col)

    def _select_cell(self, row: int, col: int) -> None:
        if self.solving or self.generating or self.completed:
            return
        self.sel = (row, col)
        self.render()

    def enter_num(self, number: int) -> None:
        if self.sel is None or self.solving or self.generating or self.completed:
            return
        row, col = self.sel
        if self.given[row][col]:
            self.set_status("Cannot edit a clue cell.", C["accent2"])
            return

        if self.note_mode and number > 0:
            self._push_undo()
            self.last_hint_cell = None
            if number in self.notes[row][col]:
                self.notes[row][col].discard(number)
            else:
                self.notes[row][col].add(number)
        else:
            if self.board[row][col] == number:
                return
            self._push_undo()
            self.last_hint_cell = None
            self.board[row][col] = number
            self.notes[row][col].clear()
            if number:
                self.move_count += 1

        self._update_counters()
        self.current_analysis = analyze_difficulty(self.board)
        self._refresh_analysis_label()
        self.render()
        self._check_complete()

    def undo(self) -> None:
        if self.completed or not self.undo_stack:
            return
        self.redo_stack.append(self._make_snapshot())
        self._restore_snapshot(self.undo_stack.pop())
        self.set_status("Undo applied.", C["accent"])

    def redo(self) -> None:
        if self.completed or not self.redo_stack:
            return
        self.undo_stack.append(self._make_snapshot())
        self._restore_snapshot(self.redo_stack.pop())
        self.set_status("Redo applied.", C["accent"])

    def load_builtin(self, difficulty: str) -> None:
        self.current_diff = difficulty
        puzzle = copy_board(BUILTIN_PUZZLES[difficulty])
        self.board = puzzle
        self.solution = solved_copy(puzzle) or copy_board(puzzle)
        self.current_analysis = analyze_difficulty(puzzle)
        self.last_hint_cell = None
        self.given = [[puzzle[row][col] != 0 for col in range(9)] for row in range(9)]
        self._reset_game_state()
        self._highlight_diff(difficulty)
        self._reset_timer()
        self._start_timer()
        self.render()
        self.set_status(f"{difficulty} puzzle loaded.", C["txt_muted"])

    def generate_new(self) -> None:
        if self.generating:
            return
        self.generating = True
        self.gen_btn.config(text="GENERATING...", fg=C["gold"])
        self.set_status("Generating a random puzzle...", C["purple"])

        def run() -> None:
            try:
                puzzle, solution, analysis = generate_puzzle_with_metadata(self.current_diff)
            except Exception as exc:  # pragma: no cover
                self.root.after(0, lambda error=exc: self._on_generation_failed(error))
                return
            self.root.after(0, lambda: self._on_generated(puzzle, solution, analysis))

        threading.Thread(target=run, daemon=True).start()

    def _on_generation_failed(self, exc: Exception) -> None:
        self.generating = False
        self.gen_btn.config(text="GENERATE", fg=C["purple"])
        self.set_status(f"Generation failed: {exc}", C["red"])

    def _on_generated(self, puzzle: list[list[int]], solution: list[list[int]], analysis: dict[str, float | int | str]) -> None:
        self.generating = False
        self.gen_btn.config(text="GENERATE", fg=C["purple"])
        self.board = puzzle
        self.solution = solution
        self.current_analysis = analysis
        self.last_hint_cell = None
        self.given = [[puzzle[row][col] != 0 for col in range(9)] for row in range(9)]
        self._reset_game_state()
        self._reset_timer()
        self._start_timer()
        self.render()
        self.set_status(f"Random {self.current_diff} puzzle generated. Estimated {analysis['label']}.", C["purple"])

    def _reset_game_state(self) -> None:
        self.notes = [[set() for _ in range(9)] for _ in range(9)]
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.sel = None
        self.solving = False
        self.note_mode = False
        self.last_hint_cell = None
        self.assisted_run = False
        self.completed = False
        self.note_toggle.config(text="NOTES: OFF", fg=C["txt_muted"], highlightbackground=C["border"])
        self.move_count = 0
        self.hint_count = 0
        self._update_counters()
        self._refresh_analysis_label()

    def _highlight_diff(self, difficulty: str) -> None:
        for diff, (btn, accent, bg2) in self.diff_btns.items():
            if diff == difficulty:
                btn.config(bg=bg2, fg=accent, highlightbackground=accent)
            else:
                btn.config(bg=C["surface2"], fg=C["txt_muted"], highlightbackground=C["border"])

    def _reset_diff_btn(self, btn: tk.Label, difficulty: str) -> None:
        if difficulty != self.current_diff:
            btn.config(fg=C["txt_muted"])

    def _new_same_diff(self) -> None:
        self.load_builtin(self.current_diff)

    def solve_puzzle(self) -> None:
        if self.solving or self.generating or self.completed:
            return
        self.solving = True
        self.set_status("Solving...", C["accent"])

        def run() -> None:
            board_copy = copy_board(self.board)
            start = time.perf_counter()
            solved = solve_board(board_copy)
            elapsed_ms = (time.perf_counter() - start) * 1000
            self.root.after(0, lambda: self._on_solved(board_copy, solved, elapsed_ms))

        threading.Thread(target=run, daemon=True).start()

    def _on_solved(self, solved_board_data: list[list[int]], solved: bool, elapsed_ms: float) -> None:
        self.solving = False
        if not solved:
            self.set_status("No solution exists for this puzzle.", C["red"])
            return
        self.board = solved_board_data
        self.current_analysis = analyze_difficulty(self.board)
        self.last_hint_cell = None
        self.render()
        self._refresh_analysis_label()
        self._stop_timer()
        self.set_status(f"Solved in {elapsed_ms:.2f} ms.", C["green"])
        self._update_stats(auto=True)
        self.root.after(300, lambda: self.show_win_popup(auto_solved=True))

    def validate_puzzle(self) -> None:
        if self.completed:
            self.set_status("Puzzle already complete.", C["green"])
            return
        errors = 0
        filled = 0
        for row in range(9):
            for col in range(9):
                value = self.board[row][col]
                if not value:
                    continue
                filled += 1
                if not is_valid(self.board, row, col, value):
                    errors += 1

        self.render()
        if errors:
            self.set_status(f"{errors} conflict(s) found and highlighted.", C["red"])
        elif filled == 81:
            self._check_complete()
        else:
            self.set_status(f"No conflicts. {81 - filled} cells remaining.", C["green"])

    def give_hint(self) -> None:
        if self.solving or self.generating:
            return
        if self.completed:
            self.set_status("Puzzle already complete.", C["green"])
            return

        empty_cells = [(row, col) for row in range(9) for col in range(9) if self.board[row][col] == 0]
        if not empty_cells:
            self.set_status("Puzzle is already complete.", C["green"])
            return

        if self.sel and self.board[self.sel[0]][self.sel[1]] == 0:
            row, col = self.sel
        else:
            row, col = choice(empty_cells)
        value = self.solution[row][col]
        if value == 0:
            solved = solved_copy(self.board)
            if solved is None:
                self.set_status("Cannot compute a hint for an invalid puzzle.", C["red"])
                return
            self.solution = solved
            value = solved[row][col]

        self._push_undo()
        self.board[row][col] = value
        self.notes[row][col].clear()
        self.sel = (row, col)
        self.last_hint_cell = (row, col)
        self.hint_count += 1
        self.assisted_run = True
        self._update_counters()
        self.current_analysis = analyze_difficulty(self.board)
        self._refresh_analysis_label()
        self.render()
        self.set_status(f"Hint: row {row + 1}, col {col + 1} = {value}", C["gold"])
        self._check_complete()

    def clear_board(self) -> None:
        if self.completed:
            self.set_status("Start a new puzzle to play again.", C["accent2"])
            return
        self._push_undo()
        for row in range(9):
            for col in range(9):
                if not self.given[row][col]:
                    self.board[row][col] = 0
                    self.notes[row][col].clear()
        self.sel = None
        self.last_hint_cell = None
        self.move_count = 0
        self.hint_count = 0
        self._update_counters()
        self.current_analysis = analyze_difficulty(self.board)
        self._refresh_analysis_label()
        self._reset_timer()
        self._start_timer()
        self.render()
        self.set_status("Board cleared and original clues restored.", C["txt_muted"])

    def _toggle_note_mode(self, _event: tk.Event | None = None) -> None:
        if self.completed:
            self.set_status("Notes are disabled after completion.", C["accent2"])
            return
        self.note_mode = not self.note_mode
        if self.note_mode:
            self.note_toggle.config(text="NOTES: ON", fg=C["accent2"], highlightbackground=C["accent2"])
        else:
            self.note_toggle.config(text="NOTES: OFF", fg=C["txt_muted"], highlightbackground=C["border"])

    def set_status(self, message: str, color: str | None = None) -> None:
        self.status_var.set(f"  {message}")
        self.status_bar.config(fg=color or C["txt_muted"])

    def _update_stats(self, auto: bool = False) -> None:
        if auto:
            self.stats["total_auto"] += 1
        else:
            self.stats["total_solved"] += 1
            if not self.assisted_run:
                self.stats["streak"] += 1
                prev_best = self.stats["best_times"].get(self.current_diff)
                if prev_best is None or self.elapsed < prev_best:
                    self.stats["best_times"][self.current_diff] = self.elapsed

        self.lbl_streak.config(text=str(self.stats["streak"]))
        error = save_stats(self.stats)
        if error:
            self.set_status(error, C["accent2"])

    def show_win_popup(self, auto_solved: bool = False) -> None:
        popup = tk.Toplevel(self.root)
        popup.title("Puzzle Complete")
        popup.configure(bg=C["bg"])
        popup.resizable(False, False)
        popup.grab_set()

        width, height = 400, 340
        screen_x = self.root.winfo_x() + self.root.winfo_width() // 2 - width // 2
        screen_y = self.root.winfo_y() + self.root.winfo_height() // 2 - height // 2
        popup.geometry(f"{width}x{height}+{screen_x}+{screen_y}")

        tk.Frame(popup, bg=C["accent"] if auto_solved else C["green"], height=4).pack(fill="x")
        inner = tk.Frame(popup, bg=C["bg"], padx=28, pady=20)
        inner.pack(fill="both", expand=True)
        title = "Puzzle Solved!" if auto_solved else "Puzzle Complete"
        title_color = C["accent"] if auto_solved else C["green"]
        tk.Label(inner, text=title, font=tkfont.Font(family="Segoe UI", size=20, weight="bold"), bg=C["bg"], fg=title_color).pack(pady=(6, 10))

        if auto_solved:
            message = "Solved automatically by the engine."
        elif self.assisted_run:
            message = "Completed with hints. Progress saved as an assisted solve."
        else:
            message = "Nice work. Your stats were updated."
        tk.Label(inner, text=message, font=tkfont.Font(family="Segoe UI", size=10), bg=C["bg"], fg=C["txt_muted"]).pack()

        minutes, seconds = divmod(self.elapsed, 60)
        best = self.stats["best_times"].get(self.current_diff)
        best_str = f"{best // 60:02d}:{best % 60:02d}" if best is not None else "--:--"

        stats_frame = tk.Frame(inner, bg=C["surface2"], highlightbackground=C["border"], highlightthickness=1)
        stats_frame.pack(fill="x", pady=14)
        summary = [("TIME", f"{minutes:02d}:{seconds:02d}", C["accent"]), ("BEST", best_str, C["purple"]), ("MOVES", str(self.move_count), C["gold"]), ("HINTS", str(self.hint_count), C["accent2"]), ("STREAK", str(self.stats["streak"]), C["purple"])]
        if self.assisted_run and not auto_solved:
            summary[1] = ("BEST", "ASSIST", C["accent2"])
        for label, value, color in summary:
            col = tk.Frame(stats_frame, bg=C["surface2"], padx=10, pady=10)
            col.pack(side="left", expand=True)
            tk.Label(col, text=label, font=tkfont.Font(family="Segoe UI", size=7, weight="bold"), bg=C["surface2"], fg=C["txt_muted"]).pack()
            tk.Label(col, text=value, font=tkfont.Font(family="Consolas", size=13, weight="bold"), bg=C["surface2"], fg=color).pack()

        btn_row = tk.Frame(inner, bg=C["bg"])
        btn_row.pack(fill="x")
        tk.Button(btn_row, text="Play Again", font=self.fnt_btn, bg=C["accent"], fg=C["bg"], relief="flat", bd=0, command=lambda: [popup.destroy(), self.load_builtin(self.current_diff)]).pack(side="left", fill="x", expand=True, padx=(0, 5))
        tk.Button(btn_row, text="Close", font=self.fnt_btn, bg=C["surface2"], fg=C["txt_muted"], relief="flat", bd=0, command=popup.destroy).pack(side="left", fill="x", expand=True)

    def _check_complete(self) -> None:
        if is_complete_and_valid(self.board):
            if self.completed:
                return
            self.completed = True
            self.note_mode = False
            self.sel = None
            self._stop_timer()
            self.note_toggle.config(text="NOTES: OFF", fg=C["txt_muted"], highlightbackground=C["border"])
            status = "Congratulations. Assisted puzzle complete." if self.assisted_run else "Congratulations. Puzzle complete."
            self.set_status(status, C["green"])
            self.render()
            self._update_stats(auto=False)
            self.root.after(300, lambda: self.show_win_popup(auto_solved=False))

    def _on_key(self, event: tk.Event) -> None:
        if self.completed and event.keysym not in ("n", "N"):
            return
        key = event.keysym
        if key in [str(i) for i in range(1, 10)]:
            self.enter_num(int(key))
        elif key in ("BackSpace", "Delete", "0"):
            self.enter_num(0)
        elif key in ("n", "N"):
            self._toggle_note_mode()
        elif key in ("s", "S"):
            self.solve_puzzle()
        elif key in ("h", "H"):
            self.give_hint()
        elif self.sel:
            row, col = self.sel
            if key == "Right":
                self.sel = (row, min(8, col + 1))
            elif key == "Left":
                self.sel = (row, max(0, col - 1))
            elif key == "Down":
                self.sel = (min(8, row + 1), col)
            elif key == "Up":
                self.sel = (max(0, row - 1), col)
            self.render()

    def _start_timer(self) -> None:
        if self._running:
            return
        self._running = True
        self._schedule_next_tick()

    def _schedule_next_tick(self) -> None:
        self._timer_id = self.root.after(1000, self._tick)

    def _stop_timer(self) -> None:
        self._running = False
        if self._timer_id is not None:
            self.root.after_cancel(self._timer_id)
            self._timer_id = None

    def _reset_timer(self) -> None:
        self._stop_timer()
        self.elapsed = 0
        self._refresh_timer_label()

    def _tick(self) -> None:
        if not self._running:
            return
        self.elapsed += 1
        self._refresh_timer_label()
        self._schedule_next_tick()

    def _on_close(self) -> None:
        self._stop_timer()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
