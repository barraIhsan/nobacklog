"""Test untuk fungsi bantu di helpers.py.

Fungsi-fungsi ini dipakai untuk membaca input user di berbagai menu.
"""

import unittest

from helpers import (
    ask_number,
    ask_score_with_keep,
    choose_from_list,
    choose_option_with_keep,
    input_with_keep,
)

from .support import run_cli
import re

# Tambahkan fungsi bantuan ini di dalam file test_auth.py
def strip_ansi(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


class ChooseFromListTests(unittest.TestCase):
    """Menguji pemilihan opsi dari daftar bernomor."""
    def test_returns_selected_option(self):
        result, _ = run_cli(choose_from_list, "Pilih:", ["A", "B"], inputs=["2"])

        self.assertEqual(result, "B")

    def test_retries_until_valid_choice(self):
        result, output = run_cli(
            choose_from_list,
            "Pilih:",
            ["A", "B"],
            inputs=["abc", "0", "3", "1"],
        )

        self.assertEqual(result, "A")
        self.assertEqual(output.count("Pilihan tidak valid."), 3)


class ChooseOptionWithKeepTests(unittest.TestCase):
    """Menguji pemilihan opsi yang bisa mempertahankan nilai lama."""
    def test_empty_input_keeps_current_value(self):
        result, _ = run_cli(choose_option_with_keep, "Status", ["A", "B"], "A", inputs=[""])

        self.assertEqual(result, "A")

    def test_returns_selected_option(self):
        result, _ = run_cli(choose_option_with_keep, "Status", ["A", "B"], "A", inputs=["2"])

        self.assertEqual(result, "B")

    def test_retries_until_valid_choice(self):
        result, output = run_cli(
            choose_option_with_keep,
            "Status",
            ["A", "B"],
            "A",
            inputs=["x", "9", "2"],
        )
        clean_output = strip_ansi(output)
        self.assertEqual(result, "B")
        self.assertEqual(clean_output.count("Pilihan tidak valid."), 2)


class AskNumberTests(unittest.TestCase):
    """Menguji input angka."""
    def test_returns_none_for_empty_input(self):
        result, _ = run_cli(ask_number, "Angka: ", inputs=[""])

        self.assertIsNone(result)

    def test_returns_number_for_digits(self):
        result, _ = run_cli(ask_number, "Angka: ", inputs=["12"])

        self.assertEqual(result, 12)

    def test_retries_for_non_number(self):
        result, output = run_cli(ask_number, "Angka: ", inputs=["abc", "7"])

        self.assertEqual(result, 7)
        clean_output = strip_ansi(output)
        self.assertIn("Masukkan angka yang benar.", clean_output)


class AskScoreWithKeepTests(unittest.TestCase):
    """Menguji input skor yang bisa mempertahankan nilai lama."""
    def test_empty_input_keeps_current_value(self):
        result, _ = run_cli(ask_score_with_keep, "Skor", 8, inputs=[""])

        self.assertEqual(result, 8)

    def test_empty_input_keeps_none(self):
        result, _ = run_cli(ask_score_with_keep, "Skor", None, inputs=[""])

        self.assertIsNone(result)

    def test_returns_float_score(self):
        result, _ = run_cli(ask_score_with_keep, "Skor", None, inputs=["4.5"])

        self.assertEqual(result, 4.5)

    def test_retries_for_non_number(self):
        result, output = run_cli(ask_score_with_keep, "Skor", None, inputs=["abc", "3"])

        self.assertEqual(result, 3.0)
        clean_output = strip_ansi(output)
        self.assertIn("Masukkan angka yang benar.", clean_output)


class InputWithKeepTests(unittest.TestCase):
    """Menguji input teks yang bisa mempertahankan nilai lama."""
    def test_empty_input_keeps_current_value(self):
        result, _ = run_cli(input_with_keep, "Nama", "Lama", inputs=[""])

        self.assertEqual(result, "Lama")

    def test_returns_new_trimmed_value(self):
        result, _ = run_cli(input_with_keep, "Nama", "Lama", inputs=["  Baru  "])

        self.assertEqual(result, "Baru")

    def test_none_current_becomes_empty_string(self):
        result, _ = run_cli(input_with_keep, "Nama", None, inputs=[""])

        self.assertEqual(result, "")
