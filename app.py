"""
Word Search Grid Maker
A beginner-friendly Tkinter desktop application to create printable word-search puzzles.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import os
import tempfile
import webbrowser

# ──────────────────────────────────────────────
# Core Logic (pure functions – also used by tests)
# ──────────────────────────────────────────────

def validate_word(word: str):
    """
    Strip whitespace, convert to uppercase, and verify the word contains
    only ASCII letters.  Returns (cleaned_word, error_message).
    error_message is None on success.
    """
    word = word.strip().upper()
    if not word:
        return "", "Word is empty."
    if not word.isalpha() or not word.isascii():
        return word, f"'{word}' contains invalid characters. Use English letters only."
    return word, None


def compute_grid_size(words: list[str]):
    """
    Calculate a grid that can hold every word in its own row.
    cols  = max(longest word length, 10)
    rows  = max(number of words * 2, 10)   – gives visual breathing room
    """
    if not words:
        return 10, 10
    cols = max(len(w) for w in words)
    cols = max(cols, 10)
    rows = max(len(words) * 2, 10)
    return rows, cols


def generate_grid(words: list[str]):
    """
    Build a grid (list of lists) large enough for all words.
    Each word is placed horizontally, one word per row, starting at column 0.
    Remaining empty cells are filled with random uppercase letters.

    Returns (grid, placed_words) where placed_words is a list of
    (word, row, col) tuples.
    """
    rows, cols = compute_grid_size(words)

    # Initialise grid with None (empty)
    grid = [[None] * cols for _ in range(rows)]
    placed_words = []

    # Place each word in a dedicated row (every other row for readability)
    for idx, word in enumerate(words):
        row = idx * 2  # rows 0, 2, 4, …
        if row >= rows:
            row = rows - 1  # safety fallback
        col = 0
        for ch_idx, ch in enumerate(word):
            if col + ch_idx < cols:
                grid[row][col + ch_idx] = ch
        placed_words.append((word, row, col))

    # Fill empty cells with random uppercase letters
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] is None:
                grid[r][c] = random.choice(string.ascii_uppercase)

    return grid, placed_words


def grid_to_text(grid: list[list[str]], words: list[str]) -> str:
    """Convert grid to a plain-text string suitable for printing."""
    lines = ["WORD SEARCH PUZZLE", "=" * 40, ""]
    for row in grid:
        lines.append("  ".join(row))
    lines += ["", "Words to Find:", "-" * 20]
    for w in words:
        lines.append(f"  • {w}")
    return "\n".join(lines)


def grid_to_html(grid: list[list[str]], words: list[str]) -> str:
    """Convert grid to a print-friendly HTML page."""
    cell_style = (
        "width:28px;height:28px;text-align:center;vertical-align:middle;"
        "font-size:16px;font-weight:bold;font-family:monospace;"
        "border:1px solid #ccc;"
    )
    rows_html = ""
    for row in grid:
        cells = "".join(f"<td style='{cell_style}'>{ch}</td>" for ch in row)
        rows_html += f"<tr>{cells}</tr>\n"

    word_list = "".join(f"<li>{w}</li>" for w in words)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Word Search Puzzle</title>
<style>
  body {{ font-family: 'Segoe UI', sans-serif; padding: 30px; }}
  h1 {{ color: #1a5276; }}
  table {{ border-collapse: collapse; margin-bottom: 24px; }}
  ul {{ list-style: disc; padding-left: 20px; font-size: 18px; }}
  @media print {{ button {{ display: none; }} }}
</style>
</head>
<body>
<h1>Word Search Puzzle</h1>
<table>{rows_html}</table>
<h2>Words to Find</h2>
<ul>{word_list}</ul>
<button onclick="window.print()" style="padding:8px 20px;font-size:14px;cursor:pointer;">
  🖨 Print
</button>
</body>
</html>"""


# ──────────────────────────────────────────────
# GUI Application
# ──────────────────────────────────────────────

WORD_COUNT = 8
BG        = "#f0f4f8"
ACCENT    = "#1a6fa8"
TEAL      = "#0e8a7c"
HEADER_BG = "#1a5276"
FONT_MAIN = ("Segoe UI", 11)
FONT_BOLD = ("Segoe UI", 11, "bold")
FONT_TITLE= ("Segoe UI", 20, "bold")
FONT_CELL = ("Courier New", 14, "bold")
FONT_SMALL= ("Segoe UI", 9)


class WordSearchApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Word Search Grid Maker")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.minsize(700, 550)

        self._grid_data   = []   # list[list[str]]
        self._words_used  = []   # list[str]

        self._build_ui()
        self._update_buttons()

        # Centre window on screen
        self.update_idletasks()
        w, h = 900, 720
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    # ── UI construction ──────────────────────────────────────

    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self, bg=HEADER_BG)
        header.pack(fill=tk.X)
        tk.Label(
            header, text="Word Search Grid Maker",
            font=FONT_TITLE, fg="white", bg=HEADER_BG, pady=14
        ).pack()
        tk.Label(
            header, text="Enter up to 8 words · Generate · Print",
            font=FONT_SMALL, fg="#aed6f1", bg=HEADER_BG, pady=0
        ).pack(pady=(0, 10))

        # ── Main scrollable canvas ──
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(canvas, bg=BG)
        self._canvas_window = canvas.create_window((0, 0), window=self._inner, anchor="nw")

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_configure(event):
            canvas.itemconfig(self._canvas_window, width=event.width)

        self._inner.bind("<Configure>", _on_frame_configure)
        canvas.bind("<Configure>", _on_canvas_configure)

        # Mouse-wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        self._build_input_section(self._inner)
        self._build_buttons_section(self._inner)
        self._build_puzzle_section(self._inner)

    def _build_input_section(self, parent):
        frame = tk.LabelFrame(
            parent, text=" ✏  Enter Your Words ",
            font=FONT_BOLD, bg=BG, fg=ACCENT,
            relief=tk.GROOVE, bd=2, padx=16, pady=12
        )
        frame.pack(fill=tk.X, padx=20, pady=(18, 8))

        tk.Label(
            frame,
            text="Type a word in each field (English letters only). "
                 "Empty fields are ignored.",
            font=FONT_SMALL, fg="#555", bg=BG
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        self._word_vars = []
        self._word_entries = []

        cols = 2  # two columns of 4 entries each
        for i in range(WORD_COUNT):
            col_offset = (i // 4) * 2
            row = (i % 4) + 1
            var = tk.StringVar()
            self._word_vars.append(var)

            lbl = tk.Label(frame, text=f"Word {i+1}:", font=FONT_MAIN, bg=BG, fg="#333", width=7, anchor="e")
            lbl.grid(row=row, column=col_offset, padx=(8, 4), pady=5, sticky="e")

            entry = tk.Entry(
                frame, textvariable=var,
                font=FONT_MAIN, width=16, relief=tk.SOLID, bd=1
            )
            entry.grid(row=row, column=col_offset + 1, padx=(0, 20), pady=5, sticky="w")
            self._word_entries.append(entry)

        # Allow 4 rows of entries across 4 columns
        for c in range(4):
            frame.columnconfigure(c, weight=1)

    def _build_buttons_section(self, parent):
        frame = tk.Frame(parent, bg=BG)
        frame.pack(pady=8)

        btn_style = dict(font=FONT_BOLD, relief=tk.FLAT, cursor="hand2", padx=18, pady=8, bd=0)

        self._btn_generate = tk.Button(
            frame, text="⚙  Generate Puzzle",
            bg=ACCENT, fg="white",
            activebackground="#155d8e", activeforeground="white",
            command=self._on_generate,
            **btn_style
        )
        self._btn_generate.grid(row=0, column=0, padx=8)

        self._btn_new = tk.Button(
            frame, text="🔄  New Grid (same words)",
            bg=TEAL, fg="white",
            activebackground="#0b6b5e", activeforeground="white",
            command=self._on_new_grid,
            **btn_style
        )
        self._btn_new.grid(row=0, column=1, padx=8)

        self._btn_print = tk.Button(
            frame, text="🖨  Print Puzzle",
            bg="#7d6608", fg="white",
            activebackground="#5d5008", activeforeground="white",
            command=self._on_print,
            **btn_style
        )
        self._btn_print.grid(row=0, column=2, padx=8)

        self._btn_clear = tk.Button(
            frame, text="✖  Clear",
            bg="#922b21", fg="white",
            activebackground="#6e1f19", activeforeground="white",
            command=self._on_clear,
            **btn_style
        )
        self._btn_clear.grid(row=0, column=3, padx=8)

    def _build_puzzle_section(self, parent):
        # Words-to-find label
        self._words_label_frame = tk.LabelFrame(
            parent, text=" 🔍  Words to Find ",
            font=FONT_BOLD, bg=BG, fg=TEAL,
            relief=tk.GROOVE, bd=2, padx=16, pady=10
        )
        self._words_label_frame.pack(fill=tk.X, padx=20, pady=(8, 4))
        self._words_display = tk.Label(
            self._words_label_frame,
            text="(no puzzle generated yet)",
            font=FONT_MAIN, bg=BG, fg="#777", wraplength=800, justify=tk.LEFT
        )
        self._words_display.pack(anchor="w")

        # Grid display
        self._grid_frame_outer = tk.LabelFrame(
            parent, text=" 📋  Puzzle Grid ",
            font=FONT_BOLD, bg=BG, fg=ACCENT,
            relief=tk.GROOVE, bd=2, padx=16, pady=14
        )
        self._grid_frame_outer.pack(fill=tk.BOTH, expand=True, padx=20, pady=(4, 20))

        self._grid_container = tk.Frame(self._grid_frame_outer, bg=BG)
        self._grid_container.pack(anchor="center")

        self._status_label = tk.Label(
            self._grid_frame_outer,
            text="",
            font=FONT_SMALL, bg=BG, fg="#1a8a6a"
        )
        self._status_label.pack(pady=(6, 0))

    # ── Button handlers ──────────────────────────────────────

    def _collect_valid_words(self):
        """Read entry fields, validate, and return list of valid words.
           Shows an error dialog on invalid input and returns None."""
        words = []
        errors = []
        for i, var in enumerate(self._word_vars):
            raw = var.get()
            if not raw.strip():
                continue  # skip empty fields
            cleaned, err = validate_word(raw)
            if err:
                errors.append(f"Field {i+1}: {err}")
            else:
                words.append(cleaned)

        if errors:
            messagebox.showerror("Invalid Input", "\n".join(errors))
            return None

        if not words:
            messagebox.showwarning("No Words", "Please enter at least one word.")
            return None

        return words

    def _render_grid(self, grid):
        """Draw the letter grid inside _grid_container."""
        for widget in self._grid_container.winfo_children():
            widget.destroy()

        cell_bg  = "#ffffff"
        cell_bd  = "#cdd8e3"

        for r, row in enumerate(grid):
            for c, ch in enumerate(row):
                cell = tk.Label(
                    self._grid_container, text=ch,
                    font=FONT_CELL,
                    width=2, height=1,
                    bg=cell_bg, fg="#1a2d40",
                    relief=tk.SOLID, bd=1,
                    padx=4, pady=4,
                    highlightbackground=cell_bd
                )
                cell.grid(row=r, column=c, padx=1, pady=1)

    def _on_generate(self):
        words = self._collect_valid_words()
        if words is None:
            return

        # Check grid feasibility
        _, cols = compute_grid_size(words)
        for w in words:
            if len(w) > cols:  # shouldn't happen but guard anyway
                messagebox.showerror(
                    "Word Too Long",
                    f"'{w}' is too long for the grid. Shorten it to {cols} letters or fewer."
                )
                return

        grid, _ = generate_grid(words)
        self._grid_data  = grid
        self._words_used = words

        self._render_grid(grid)
        self._words_display.config(
            text="   ".join(words),
            fg="#1a5276"
        )
        self._status_label.config(
            text=f"✔  Puzzle generated! Grid size: {len(grid)} rows × {len(grid[0])} columns",
            fg="#1a8a6a"
        )
        self._update_buttons()

    def _on_new_grid(self):
        if not self._words_used:
            messagebox.showinfo("No Words", "Generate a puzzle first.")
            return
        grid, _ = generate_grid(self._words_used)
        self._grid_data = grid
        self._render_grid(grid)
        self._status_label.config(
            text="✔  Fresh grid generated with the same words!",
            fg="#1a8a6a"
        )

    def _on_print(self):
        if not self._grid_data:
            messagebox.showinfo("Nothing to Print", "Please generate a puzzle first.")
            return

        html = grid_to_html(self._grid_data, self._words_used)

        try:
            fd, path = tempfile.mkstemp(suffix=".html", prefix="word_search_")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(html)
            webbrowser.open(f"file:///{path.replace(os.sep, '/')}")
            self._status_label.config(
                text="✔  Puzzle opened in browser. Use your browser's Print (Ctrl+P) to print.",
                fg="#7d5a00"
            )
        except Exception as exc:
            messagebox.showerror("Print Error", f"Could not open browser:\n{exc}")

    def _on_clear(self):
        for var in self._word_vars:
            var.set("")
        for widget in self._grid_container.winfo_children():
            widget.destroy()
        self._grid_data  = []
        self._words_used = []
        self._words_display.config(text="(no puzzle generated yet)", fg="#777")
        self._status_label.config(text="")
        self._update_buttons()

    def _update_buttons(self):
        has_puzzle = bool(self._grid_data)
        state_with = tk.NORMAL if has_puzzle else tk.DISABLED

        for btn in (self._btn_new, self._btn_print):
            btn.config(state=state_with)

        # Always enable generate & clear
        self._btn_generate.config(state=tk.NORMAL)
        self._btn_clear.config(state=tk.NORMAL)


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────

if __name__ == "__main__":
    app = WordSearchApp()
    app.mainloop()
