"""Test untuk autentikasi dan profil user.

Setiap method `test_...` mewakili satu skenario pengujian.
Nama method memakai bahasa Inggris agar sama dengan nama fungsi di auth.py.
"""

import hashlib
import unittest
import re

# Tambahkan fungsi bantuan ini di dalam file test_auth.py
def strip_ansi(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


from auth import (
    change_password,
    edit_profile,
    guest_login,
    hash_password,
    login,
    register,
    show_profile,
)

from .support import DatabaseTestCase, run_cli


class HashPasswordTests(unittest.TestCase):
    """Menguji fungsi hash password."""
    def test_hash_password_uses_sha256(self):
        expected = hashlib.sha256("rahasia".encode()).hexdigest()
        self.assertEqual(hash_password("rahasia"), expected)

    def test_hash_password_is_deterministic(self):
        self.assertEqual(hash_password("sama"), hash_password("sama"))
        self.assertNotEqual(hash_password("sama"), hash_password("beda"))


class RegisterTests(DatabaseTestCase):
    """Menguji registrasi akun baru."""
    def test_register_saves_new_user(self):
        _, output = run_cli(
            register,
            inputs=["budi", "Budi Santoso", "budi@example.com", "rahasia", "rahasia"],
        )
        clean_output = strip_ansi(output)
        self.assertIn("Registrasi berhasil", clean_output)
        user = self.fetch_one("SELECT * FROM user WHERE username = ?", ("budi",))
        self.assertIsNotNone(user)
        self.assertEqual(user["name"], "Budi Santoso")
        self.assertEqual(user["email"], "budi@example.com")
        self.assertEqual(user["password_hash"], hash_password("rahasia"))

    def test_register_rejects_invalid_input(self):
        cases = [
            (["", "Budi", "budi@example.com", "rahasia", "rahasia"], "Semua data wajib diisi."),
            (["bu@di", "Budi", "budi@example.com", "rahasia", "rahasia"], "Username tidak boleh mengandung karakter '@'"),
            (["budi", "Budi", "budi", "rahasia", "rahasia"], "Format email tidak valid"),
            (["budi", "Budi", "budi@example.com", "123", "123"], "Password minimal 6 karakter"),
            (["budi", "Budi", "budi@example.com", "rahasia", "beda"], "Konfirmasi Password tidak cocok"),
        ]

        # subTest menjalankan blok yang sama untuk beberapa variasi data.
        # Kalau satu variasi gagal, variasi lain tetap dijalankan.
        for inputs, message in cases:
            with self.subTest(message=message):
                _, output = run_cli(register, inputs=inputs)
                clean_output = strip_ansi(output)
                self.assertIn(message, clean_output)
                self.assertEqual(
                    self.fetch_one("SELECT COUNT(*) AS total FROM user")["total"], 0
                )

    def test_register_rejects_duplicate_username(self):
        self.create_user(username="budi", email="budi@example.com")
        _, output = run_cli(
            register,
            inputs=["budi", "Budi Lain", "lain@example.com", "rahasia", "rahasia"],
        )
        clean_output = strip_ansi(output)
        self.assertIn("Username atau email sudah dipakai.", clean_output)
        self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM user")["total"], 1)

    def test_register_rejects_duplicate_email(self):
        self.create_user(username="budi", email="budi@example.com")
        _, output = run_cli(
            register,
            inputs=["budi2", "Budi Lain", "budi@example.com", "rahasia", "rahasia"],
        )
        clean_output = strip_ansi(output)
        self.assertIn("Username atau email sudah dipakai.", clean_output)
        self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM user")["total"], 1)


class LoginTests(DatabaseTestCase):
    """Menguji login dengan username, email, dan password."""
    def test_login_with_username(self):
        user_id = self.create_user()
        result, output = run_cli(login, inputs=["budi", "rahasia"])

        self.assertIsNotNone(result)
        self.assertEqual(result["user_id"], user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Selamat datang, Budi!", clean_output)

    def test_login_with_email(self):
        self.create_user()
        result, _ = run_cli(login, inputs=["budi@example.com", "rahasia"])

        self.assertIsNotNone(result)
        self.assertEqual(result["username"], "budi")

    def test_login_with_unknown_account(self):
        result, output = run_cli(login, inputs=["tidakada", "rahasia"])

        self.assertIsNone(result)
        clean_output = strip_ansi(output)
        self.assertIn("Akun tidak ditemukan.", clean_output)

    def test_login_with_wrong_password(self):
        self.create_user()
        result, output = run_cli(login, inputs=["budi", "salah"])

        clean_output = strip_ansi(output)
        self.assertIsNone(result)
        self.assertIn("Password salah.", clean_output)


class GuestLoginTests(unittest.TestCase):
    """Menguji mode guest."""
    def test_guest_login_returns_guest_user(self):
        result, output = run_cli(guest_login)
        
        clean_output = strip_ansi(output)
        self.assertEqual(result["user_id"], None)
        self.assertEqual(result["name"], "Guest")
        self.assertEqual(result["role"], "guest")
        self.assertIn("Mode Guest", clean_output)


class ShowProfileTests(DatabaseTestCase):
    """Menguji tampilan profil."""
    def test_show_profile_prints_user_data(self):
        user_id = self.create_user()
        _, output = run_cli(show_profile, {"user_id": user_id})

        clean_output = strip_ansi(output)
        self.assertIn("Profil Pengguna", clean_output)
        self.assertIn("Name     : Budi", clean_output)
        self.assertIn("Username : budi", clean_output)
        self.assertIn("Email    : budi@example.com", clean_output)
        self.assertIn("Password : ********", clean_output)

    def test_show_profile_when_user_missing(self):
        _, output = run_cli(show_profile, {"user_id": 999})

        clean_output = strip_ansi(output)
        self.assertIn("Data profil tidak ditemukan.", clean_output)


class EditProfileTests(DatabaseTestCase):
    """Menguji perubahan nama dan email profil."""
    def test_edit_profile_updates_data(self):
        user_id = self.create_user()
        user = {"user_id": user_id}
        result, output = run_cli(edit_profile, user, inputs=["Budi Baru", "baru@example.com"])

        self.assertIn("Profil berhasil diperbarui.", output)
        self.assertEqual(result["name"], "Budi Baru")
        self.assertEqual(result["email"], "baru@example.com")
        saved = self.fetch_one("SELECT * FROM user WHERE user_id = ?", (user_id,))
        self.assertEqual(saved["name"], "Budi Baru")
        self.assertEqual(saved["email"], "baru@example.com")

    def test_edit_profile_keeps_values_when_empty(self):
        user_id = self.create_user()
        user = {"user_id": user_id}
        result, output = run_cli(edit_profile, user, inputs=["", ""])

        self.assertIn("Profil berhasil diperbarui.", output)
        self.assertEqual(result["name"], "Budi")
        self.assertEqual(result["email"], "budi@example.com")

    def test_edit_profile_rejects_invalid_email(self):
        user_id = self.create_user()
        user = {"user_id": user_id}
        result, output = run_cli(edit_profile, user, inputs=["", "bukan-email"])

        self.assertIn("Format email tidak valid.", output)
        self.assertIs(result, user)
        saved = self.fetch_one("SELECT email FROM user WHERE user_id = ?", (user_id,))
        self.assertEqual(saved["email"], "budi@example.com")

    def test_edit_profile_rejects_email_used_by_other_user(self):
        user_id = self.create_user()
        self.create_user(username="siti", email="siti@example.com", name="Siti")
        user = {"user_id": user_id}
        result, output = run_cli(edit_profile, user, inputs=["", "siti@example.com"])

        self.assertIn("Email sudah digunakan oleh akun lain.", output)
        self.assertIs(result, user)
        saved = self.fetch_one("SELECT email FROM user WHERE user_id = ?", (user_id,))
        self.assertEqual(saved["email"], "budi@example.com")

    def test_edit_profile_when_user_missing(self):
        user = {"user_id": 999}
        result, output = run_cli(edit_profile, user, inputs=["Budi", "budi@example.com"])

        clean_output = strip_ansi(output)
        self.assertIn("Data profil tidak ditemukan.", clean_output)
        self.assertIs(result, user)


class ChangePasswordTests(DatabaseTestCase):
    """Menguji perubahan password."""
    def test_change_password_updates_hash(self):
        user_id = self.create_user()
        _, output = run_cli(
            change_password,
            {"user_id": user_id},
            inputs=["rahasia", "baru123", "baru123"],
        )

        self.assertIn("Password berhasil diubah.", output)
        saved = self.fetch_one("SELECT password_hash FROM user WHERE user_id = ?", (user_id,))
        self.assertEqual(saved["password_hash"], hash_password("baru123"))

    def test_change_password_rejects_empty_input(self):
        user_id = self.create_user()
        _, output = run_cli(change_password, {"user_id": user_id}, inputs=["", "", ""])
        clean_output = strip_ansi(output)
        self.assertIn("Semua data wajib diisi.", clean_output)

    def test_change_password_when_user_missing(self):
        _, output = run_cli(change_password, {"user_id": 999}, inputs=["rahasia", "baru123", "baru123"])
        clean_output = strip_ansi(output)
        self.assertIn("Akun tidak ditemukan.", clean_output)

    def test_change_password_rejects_wrong_old_password(self):
        user_id = self.create_user()
        _, output = run_cli(change_password, {"user_id": user_id}, inputs=["salah", "baru123", "baru123"])
        clean_output = strip_ansi(output)
        self.assertIn("Password lama salah.", clean_output)
        saved = self.fetch_one("SELECT password_hash FROM user WHERE user_id = ?", (user_id,))
        self.assertEqual(saved["password_hash"], hash_password("rahasia"))

    def test_change_password_rejects_short_new_password(self):
        user_id = self.create_user()
        _, output = run_cli(change_password, {"user_id": user_id}, inputs=["rahasia", "123", "123"])
        clean_output = strip_ansi(output)
        self.assertIn("Password baru minimal 6 karakter.", clean_output)

    def test_change_password_rejects_mismatched_confirmation(self):
        user_id = self.create_user()
        _, output = run_cli(change_password, {"user_id": user_id}, inputs=["rahasia", "baru123", "baru124"])
        clean_output = strip_ansi(output)
        self.assertIn("Konfirmasi password baru tidak cocok.", clean_output)
