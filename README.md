# Word Search Grid Maker

A beginner-friendly Python desktop application that lets you enter words and instantly generate a printable word-search puzzle.

---

## Features

- **Up to 8 word entry fields** with labels and helpful instructions
- **Input validation** – English letters only, trims spaces, rejects invalid characters
- **Smart grid sizing** – automatically scales to fit all words
- **Random filler letters** – unused cells filled with random uppercase letters
- **Visual grid display** – neat letter grid with consistent cell sizes
- **Words-to-Find list** – shown below the grid for easy reference
- **Print Puzzle** – opens a print-friendly HTML page in your default browser
- **Generate New Grid** – re-randomises the filler cells with the same words
- **Clear** – resets all fields and the grid instantly
- Buttons are automatically enabled/disabled based on application state

---

## Requirements

| Requirement | Details |
|---|---|
| Python version | Python 3.10 or newer (uses `list[str]` type hints) |
| External libraries | **None** – uses Python standard library only |
| GUI framework | `tkinter` (bundled with standard Python on Windows) |

---

## Running the Application

```bash
python app.py
```

> On Windows you can also double-click `app.py` if Python is associated with `.py` files.

---

## Running the Tests

```bash
python test_logic.py
```

Or, if you have pytest installed:

```bash
python -m pytest test_logic.py -v
```

---

## Project Files

| File | Purpose |
|---|---|
| `app.py` | Complete application – GUI + core puzzle logic |
| `test_logic.py` | Unit tests covering validation, grid generation, and output helpers |
| `README.md` | This file |
| `requirements.txt` | Dependency declaration (standard library only) |

---

## How to Use

1. Run `python app.py`.
2. Type a word into one or more of the 8 word fields.
3. Click **⚙ Generate Puzzle**.
4. View the puzzle grid and the word list beneath it.
5. Click **🖨 Print Puzzle** to open a print-ready page in your browser, then press `Ctrl+P`.
6. Click **🔄 New Grid** to regenerate the filler letters with the same words.
7. Click **✖ Clear** to start over.

---

## Limitations

- Words are placed **horizontally only** (left-to-right). Diagonal or vertical placement is not supported in this version.
- Each word occupies its own dedicated row; words do not intersect.
- The maximum practical word length is ~30 characters before the grid becomes very wide on screen.
- Printing relies on the operating system's default browser; the application cannot confirm whether the user actually pressed Print.
