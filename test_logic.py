"""
Unit tests for Word Search Grid Maker core logic.
Run with:  python -m pytest test_logic.py -v
   or:     python test_logic.py
"""

import unittest
import string

from app import validate_word, compute_grid_size, generate_grid, grid_to_text, grid_to_html


# ──────────────────────────────────────────────
# validate_word tests
# ──────────────────────────────────────────────

class TestValidateWord(unittest.TestCase):

    def test_valid_simple_word(self):
        word, err = validate_word("apple")
        self.assertEqual(word, "APPLE")
        self.assertIsNone(err)

    def test_uppercase_conversion(self):
        word, err = validate_word("banana")
        self.assertEqual(word, "BANANA")
        self.assertIsNone(err)

    def test_strips_leading_trailing_spaces(self):
        word, err = validate_word("  cat  ")
        self.assertEqual(word, "CAT")
        self.assertIsNone(err)

    def test_single_character_word(self):
        word, err = validate_word("A")
        self.assertEqual(word, "A")
        self.assertIsNone(err)

    def test_empty_string_returns_error(self):
        word, err = validate_word("")
        self.assertNotEqual(err, None)

    def test_whitespace_only_returns_error(self):
        word, err = validate_word("   ")
        self.assertNotEqual(err, None)

    def test_word_with_digits_returns_error(self):
        word, err = validate_word("word1")
        self.assertNotEqual(err, None)

    def test_word_with_special_chars_returns_error(self):
        word, err = validate_word("hello!")
        self.assertNotEqual(err, None)

    def test_word_with_hyphen_returns_error(self):
        word, err = validate_word("well-done")
        self.assertNotEqual(err, None)

    def test_accented_char_returns_error(self):
        word, err = validate_word("café")
        self.assertNotEqual(err, None)

    def test_long_valid_word(self):
        word, err = validate_word("pneumonoultramicroscopicsilicovolcanoconiosis")
        self.assertIsNone(err)
        self.assertEqual(word, "PNEUMONOULTRAMICROSCOPICSILICOVOLCANOCONIOSIS")


# ──────────────────────────────────────────────
# compute_grid_size tests
# ──────────────────────────────────────────────

class TestComputeGridSize(unittest.TestCase):

    def test_empty_word_list_returns_minimum(self):
        rows, cols = compute_grid_size([])
        self.assertGreaterEqual(rows, 10)
        self.assertGreaterEqual(cols, 10)

    def test_cols_at_least_as_long_as_longest_word(self):
        words = ["CAT", "ELEPHANT", "GO"]
        rows, cols = compute_grid_size(words)
        self.assertGreaterEqual(cols, len("ELEPHANT"))

    def test_cols_minimum_is_10(self):
        words = ["CAT"]
        _, cols = compute_grid_size(words)
        self.assertGreaterEqual(cols, 10)

    def test_rows_minimum_is_10(self):
        words = ["CAT"]
        rows, _ = compute_grid_size(words)
        self.assertGreaterEqual(rows, 10)

    def test_rows_scales_with_word_count(self):
        words = ["A", "B", "C", "D", "E", "F"]   # 6 words → rows >= 12
        rows, _ = compute_grid_size(words)
        self.assertGreaterEqual(rows, len(words) * 2)


# ──────────────────────────────────────────────
# generate_grid tests
# ──────────────────────────────────────────────

class TestGenerateGrid(unittest.TestCase):

    # ── Structural tests ──

    def test_single_word_returns_valid_grid(self):
        grid, placed = generate_grid(["HELLO"])
        self.assertIsInstance(grid, list)
        self.assertGreater(len(grid), 0)
        self.assertGreater(len(grid[0]), 0)

    def test_grid_is_rectangular(self):
        grid, _ = generate_grid(["CAT", "DOG", "FISH"])
        col_count = len(grid[0])
        for row in grid:
            self.assertEqual(len(row), col_count)

    def test_no_none_cells_remain(self):
        """All cells must be filled after generation."""
        grid, _ = generate_grid(["WORD", "PUZZLE"])
        for row in grid:
            for cell in row:
                self.assertIsNotNone(cell, "Found a None cell in the grid")
                self.assertIsInstance(cell, str)
                self.assertEqual(len(cell), 1)
                self.assertIn(cell, string.ascii_uppercase)

    # ── Word placement tests ──

    def test_single_word_appears_horizontally(self):
        word = "PYTHON"
        grid, placed = generate_grid([word])
        self._assert_word_in_grid(grid, placed, word)

    def test_multiple_words_all_appear(self):
        words = ["CAT", "DOG", "FISH", "BIRD"]
        grid, placed = generate_grid(words)
        for word in words:
            self._assert_word_in_grid(grid, placed, word)

    def test_different_length_words_all_appear(self):
        words = ["A", "GO", "SUN", "MOON", "STARS", "PLANET"]
        grid, placed = generate_grid(words)
        for word in words:
            self._assert_word_in_grid(grid, placed, word)

    def test_eight_words_all_appear(self):
        words = ["APPLE", "BANANA", "CHERRY", "DATE", "ELDER", "FIG", "GRAPE", "HONEY"]
        grid, placed = generate_grid(words)
        self.assertEqual(len(placed), 8)
        for word in words:
            self._assert_word_in_grid(grid, placed, word)

    def test_placed_words_list_has_correct_count(self):
        words = ["ONE", "TWO", "THREE"]
        _, placed = generate_grid(words)
        self.assertEqual(len(placed), len(words))

    def test_words_stored_as_uppercase(self):
        words = ["HELLO", "WORLD"]
        grid, placed = generate_grid(words)
        for word, row, col in placed:
            self.assertEqual(word, word.upper())

    # ── Randomness test ──

    def test_two_grids_differ(self):
        """Two separate generations (same words) should very likely differ
        because filler cells are randomised.  We run it a few times to avoid
        an extremely unlikely false failure."""
        words = ["APPLE", "MANGO"]
        results = set()
        for _ in range(5):
            grid, _ = generate_grid(words)
            flat = tuple(cell for row in grid for cell in row)
            results.add(flat)
        # At least two distinct grids in 5 tries (probability of all equal ≈ 26^-N)
        self.assertGreater(len(results), 1)

    # ── Helper ──

    def _assert_word_in_grid(self, grid, placed, word):
        """Assert the word is at its recorded position in the grid."""
        match = next((p for p in placed if p[0] == word), None)
        self.assertIsNotNone(match, f"Word '{word}' not found in placed list")
        _, row, col = match
        extracted = "".join(grid[row][col:col + len(word)])
        self.assertEqual(
            extracted, word,
            f"Expected '{word}' at row={row} col={col}, found '{extracted}'"
        )


# ──────────────────────────────────────────────
# grid_to_text tests
# ──────────────────────────────────────────────

class TestGridToText(unittest.TestCase):

    def test_output_contains_all_words(self):
        words = ["CAT", "DOG"]
        grid, _ = generate_grid(words)
        text = grid_to_text(grid, words)
        for w in words:
            self.assertIn(w, text)

    def test_output_contains_header(self):
        grid, _ = generate_grid(["TEST"])
        text = grid_to_text(grid, ["TEST"])
        self.assertIn("WORD SEARCH PUZZLE", text)


# ──────────────────────────────────────────────
# grid_to_html tests
# ──────────────────────────────────────────────

class TestGridToHtml(unittest.TestCase):

    def test_html_contains_all_words(self):
        words = ["HELLO", "WORLD"]
        grid, _ = generate_grid(words)
        html = grid_to_html(grid, words)
        for w in words:
            self.assertIn(w, html)

    def test_html_has_table_tag(self):
        grid, _ = generate_grid(["TEST"])
        html = grid_to_html(grid, ["TEST"])
        self.assertIn("<table>", html)

    def test_html_has_doctype(self):
        grid, _ = generate_grid(["TEST"])
        html = grid_to_html(grid, ["TEST"])
        self.assertIn("<!DOCTYPE html>", html)


# ──────────────────────────────────────────────
# Edge-case / integration tests
# ──────────────────────────────────────────────

class TestEdgeCases(unittest.TestCase):

    def test_single_letter_word(self):
        grid, placed = generate_grid(["A"])
        self.assertIsNotNone(grid)
        self.assertEqual(placed[0][0], "A")

    def test_all_cells_uppercase_letters(self):
        grid, _ = generate_grid(["ZEBRA", "QUEST"])
        for row in grid:
            for cell in row:
                self.assertIn(cell, string.ascii_uppercase)

    def test_word_does_not_exceed_grid_width(self):
        words = ["SUPERLONGWORD"]
        grid, placed = generate_grid(words)
        cols = len(grid[0])
        _, row, col = placed[0]
        self.assertLessEqual(col + len("SUPERLONGWORD"), cols)


# ──────────────────────────────────────────────

if __name__ == "__main__":
    unittest.main(verbosity=2)
