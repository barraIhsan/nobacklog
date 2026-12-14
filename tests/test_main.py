"""Test untuk menu CLI di main.py.

Fungsi fitur (add_media, show_backlog, dan lainnya) diganti sementara
dengan mock. Tujuannya hanya memastikan menu memanggil fungsi yang benar.
Isi setiap fitur sudah diuji di file test_auth.py, test_media.py, dan lainnya.
"""

import sqlite3
from unittest import mock

import main as app

from .support import DatabaseTestCase, run_cli
import re

# Tambahkan fungsi bantuan ini di dalam file test_auth.py
def strip_ansi(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)


USER = {"user_id": 1, "name": "Budi"}


class MainMenuTests(DatabaseTestCase):
    """Menguji menu utama setelah user login."""

    def test_menu_1_and_2_open_dashboard_and_backlog(self):
        """Pilihan 1 membuka dashboard, pilihan 2 membuka daftar media."""
        user = dict(USER)
        with (
            mock.patch.object(app, "show_dashboard") as show_dashboard,
            mock.patch.object(app, "show_backlog") as show_backlog,
        ):
            _, output = run_cli(app.main_menu, user, inputs=["1", "2", "17"])
        clean_output = strip_ansi(output)
        show_dashboard.assert_called_once_with(user["user_id"])
        show_backlog.assert_called_once_with(user["user_id"])
        self.assertIn("Logout berhasil.", clean_output)

    def test_menu_3_to_6_call_media_features(self):
        """Pilihan 3-6 memanggil tambah, ubah, hapus, dan catat progres."""
        user = dict(USER)
        with (
            mock.patch.object(app, "add_media") as add_media,
            mock.patch.object(app, "edit_media") as edit_media,
            mock.patch.object(app, "delete_media") as delete_media,
            mock.patch.object(app, "log_progress") as log_progress,
        ):
            run_cli(app.main_menu, user, inputs=["3", "4", "5", "6", "17"])

        add_media.assert_called_once_with(user["user_id"])
        edit_media.assert_called_once_with(user["user_id"])
        delete_media.assert_called_once_with(user["user_id"])
        log_progress.assert_called_once_with(user["user_id"])

    def test_menu_7_to_10_call_search_filter_sort_and_history(self):
        """Pilihan 7-10 memanggil cari, filter, urut, dan riwayat."""
        user = dict(USER)
        with (
            mock.patch.object(app, "search_media") as search_media,
            mock.patch.object(app, "filter_media") as filter_media,
            mock.patch.object(app, "sort_media") as sort_media,
            mock.patch.object(app, "show_history") as show_history,
        ):
            run_cli(app.main_menu, user, inputs=["7", "8", "9", "10", "17"])

        search_media.assert_called_once_with(user["user_id"])
        filter_media.assert_called_once_with(user["user_id"])
        sort_media.assert_called_once_with(user["user_id"])
        show_history.assert_called_once_with(user["user_id"])

    def test_menu_11_to_14_call_genre_and_favorite_features(self):
        """Pilihan 11-14 memanggil menu genre dan fitur favorite."""
        user = dict(USER)
        with (
            mock.patch.object(app, "genre_menu") as genre_menu,
            mock.patch.object(app, "append_favorite") as append_favorite,
            mock.patch.object(app, "show_media_favorite") as show_media_favorite,
            mock.patch.object(
                app, "hapus_media_dari_favorite"
            ) as hapus_media_dari_favorite,
        ):
            run_cli(app.main_menu, user, inputs=["11", "12", "13", "14", "17"])

        genre_menu.assert_called_once_with()
        append_favorite.assert_called_once_with(user["user_id"])
        show_media_favorite.assert_called_once_with(user["user_id"])
        hapus_media_dari_favorite.assert_called_once_with(user["user_id"])

    def test_menu_15_and_16_call_profile_and_media_detail(self):
        """Pilihan 15 membuka profil, pilihan 16 membuka detail media."""
        user = dict(USER)
        updated_user = {"user_id": 1, "name": "Budi Baru"}
        with (
            mock.patch.object(app, "profile_menu") as profile_menu,
            mock.patch.object(app, "show_media_detail") as show_media_detail,
        ):
            profile_menu.return_value = updated_user
            run_cli(app.main_menu, user, inputs=["15", "16", "17"])

        profile_menu.assert_called_once_with(user)
        show_media_detail.assert_called_once_with(updated_user["user_id"])

    def test_menu_17_logs_out(self):
        """Pilihan 17 keluar dari menu utama."""
        user = dict(USER)
        _, output = run_cli(app.main_menu, user, inputs=["17"])
        clean_output = strip_ansi(output)
        self.assertIn("Logout berhasil.", clean_output)

    def test_invalid_choice_shows_message(self):
        """Pilihan yang tidak ada menampilkan pesan error."""
        user = dict(USER)
        _, output = run_cli(app.main_menu, user, inputs=["99", "17"])
        clean_output = strip_ansi(output)
        self.assertIn("Pilihan tidak valid.", clean_output)


class GuestMenuTests(DatabaseTestCase):
    """Menguji menu mode guest."""

    def test_guest_menu_shows_dashboard_and_exits(self):
        """Dashboard guest menampilkan semua angka 0, lalu bisa keluar."""
        _, output = run_cli(app.guest_menu, inputs=["1", "15"])
        clean_output = strip_ansi(output)
        self.assertIn("Dashboard (Mode Guest)", clean_output)
        self.assertIn("Total media: 0", clean_output)
        self.assertIn("Ingin Dinikmati: 0", clean_output)
        self.assertIn("Sedang Dinikmati: 0", clean_output)
        self.assertIn("Ditunda: 0", clean_output)
        self.assertIn("Selesai: 0", clean_output)
        self.assertIn("Keluar dari Mode Guest.", clean_output)

    def test_restricted_feature_returns_to_guest_dashboard(self):
        """Fitur terbatas bisa dibatalkan dan kembali ke dashboard guest."""
        _, output = run_cli(app.guest_menu, inputs=["2", "2", "15"])
        clean_output = strip_ansi(output)
        self.assertIn(
            "Fitur ini hanya tersedia untuk pengguna yang sudah Login.", clean_output
        )
        self.assertIn("Keluar dari Mode Guest.", clean_output)

    def test_restricted_feature_can_go_to_login(self):
        """Fitur terbatas bisa mengarahkan user ke halaman login."""
        _, output = run_cli(app.guest_menu, inputs=["2", "1"])
        clean_output = strip_ansi(output)
        self.assertIn(
            "Fitur ini hanya tersedia untuk pengguna yang sudah Login.", clean_output
        )
        self.assertNotIn("Keluar dari Mode Guest.", clean_output)

    def test_guest_menu_rejects_invalid_choice(self):
        """Pilihan guest yang tidak ada menampilkan pesan error."""
        _, output = run_cli(app.guest_menu, inputs=["salah", "15"])
        clean_output = strip_ansi(output)
        self.assertIn("Pilihan tidak valid.", clean_output)


class GenreMenuTests(DatabaseTestCase):
    """Menguji menu Kelola Genre."""

    def test_genre_menu_dispatches_each_choice(self):
        """Pilihan 1-3 memanggil lihat, tambah, dan hapus genre."""
        with (
            mock.patch.object(app, "show_genres") as show_genres,
            mock.patch.object(app, "add_genre") as add_genre,
            mock.patch.object(app, "delete_genre") as delete_genre,
        ):
            _, output = run_cli(app.genre_menu, inputs=["1", "2", "3", "4"])

        show_genres.assert_called_once_with()
        add_genre.assert_called_once_with()
        delete_genre.assert_called_once_with()
        self.assertIn("Kelola Genre", output)

    def test_genre_menu_rejects_invalid_choice(self):
        """Pilihan genre yang tidak ada menampilkan pesan error."""
        _, output = run_cli(app.genre_menu, inputs=["x", "4"])
        clean_output = strip_ansi(output)
        self.assertIn("Pilihan tidak valid.", clean_output)


class ProfileMenuTests(DatabaseTestCase):
    """Menguji menu Profil."""

    def test_profile_menu_dispatches_edit_and_change_password(self):
        """Pilihan 1 dan 2 memanggil ubah profil dan ubah password."""
        user = dict(USER)
        updated = {"user_id": 1, "name": "Budi Baru"}

        with (
            mock.patch.object(app, "show_profile") as show_profile,
            mock.patch.object(app, "edit_profile") as edit_profile,
            mock.patch.object(app, "change_password") as change_password,
        ):
            edit_profile.return_value = updated
            result, output = run_cli(
                app.profile_menu,
                user,
                inputs=["1", "2", "0"],
            )

        # show_profile dipanggil 3 kali: awal, setelah edit, dan sebelum keluar.
        self.assertEqual(show_profile.call_count, 3)
        edit_profile.assert_called_once_with(user)
        change_password.assert_called_once_with(updated)
        self.assertIs(result, updated)
        clean_output = strip_ansi(output)
        self.assertIn("Ubah Profil", clean_output)

    def test_profile_menu_rejects_invalid_choice(self):
        """Pilihan profil yang tidak ada menampilkan pesan error."""
        user = dict(USER)
        with mock.patch.object(app, "show_profile") as show_profile:
            _, output = run_cli(app.profile_menu, user, inputs=["x", "0"])
        clean_output = strip_ansi(output)
        self.assertIn("Pilihan tidak valid.", clean_output)
        self.assertIsNotNone(show_profile)

    def test_profile_menu_returns_updated_user(self):
        """Menu profil mengembalikan data user terbaru."""
        user = dict(USER)
        updated = {"user_id": 1, "name": "Budi Baru"}
        with (
            mock.patch.object(app, "show_profile"),
            mock.patch.object(app, "edit_profile") as edit_profile,
            mock.patch.object(app, "change_password"),
        ):
            edit_profile.return_value = updated
            result, _ = run_cli(app.profile_menu, user, inputs=["1", "0"])

        self.assertIs(result, updated)


class LoginMenuTests(DatabaseTestCase):
    """Menguji menu awal: registrasi, login, guest, dan keluar."""

    def test_login_menu_dispatches_register_login_guest_and_exit(self):
        """Semua pilihan menu login memanggil fungsi yang sesuai."""
        user = dict(USER)
        with (
            mock.patch.object(app, "register") as register,
            mock.patch.object(app, "login") as login,
            mock.patch.object(app, "main_menu") as main_menu,
            mock.patch.object(app, "guest_login") as guest_login,
            mock.patch.object(app, "guest_menu") as guest_menu,
        ):
            # Login pertama berhasil, login kedua gagal.
            login.side_effect = [user, None]
            _, output = run_cli(
                app.login_menu,
                inputs=["1", "2", "2", "3", "4"],
            )

        register.assert_called_once_with()
        self.assertEqual(login.call_count, 2)
        main_menu.assert_called_once_with(user)
        guest_login.assert_called_once_with()
        guest_menu.assert_called_once_with()
        clean_output = strip_ansi(output)
        self.assertIn("Terima kasih!", clean_output)

    def test_login_menu_skips_main_menu_when_login_fails(self):
        """Kalau login gagal, menu utama tidak dibuka."""
        with (
            mock.patch.object(app, "login") as login,
            mock.patch.object(app, "main_menu") as main_menu,
        ):
            login.return_value = None
            run_cli(app.login_menu, inputs=["2", "4"])

        main_menu.assert_not_called()

    def test_login_menu_rejects_invalid_choice(self):
        """Pilihan menu login yang tidak ada menampilkan pesan error."""
        _, output = run_cli(app.login_menu, inputs=["x", "4"])
        clean_output = strip_ansi(output)
        self.assertIn("Pilihan tidak valid.", clean_output)


class MainFunctionTests(DatabaseTestCase):
    """Menguji fungsi main() sebagai titik masuk aplikasi."""

    def test_main_creates_tables_then_opens_login_menu(self):
        """main() membuat tabel dulu, baru membuka menu login."""
        with (
            mock.patch.object(app, "create_tables") as create_tables,
            mock.patch.object(app, "login_menu") as login_menu,
        ):
            app.main()

        create_tables.assert_called_once_with()
        login_menu.assert_called_once_with()

    def test_main_handles_database_error(self):
        """Kalau database error, main() menampilkan pesan dan berhenti."""
        with (
            mock.patch.object(app, "create_tables") as create_tables,
            mock.patch.object(app, "login_menu") as login_menu,
        ):
            create_tables.side_effect = sqlite3.Error("boom")
            _, output = run_cli(app.main)
        clean_output = strip_ansi(output)
        self.assertIn("Database error: boom", clean_output)
        login_menu.assert_not_called()
