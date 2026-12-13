import sqlite3
from contextlib import ExitStack
from unittest import mock

import main as app

from .support import DatabaseTestCase, run_cli


class MainMenuTests(DatabaseTestCase):
    def test_every_menu_choice_dispatches_to_its_feature(self):
        user = {"user_id": 1, "name": "Budi"}
        names = [
            "show_dashboard",
            "show_backlog",
            "add_media",
            "edit_media",
            "delete_media",
            "log_progress",
            "search_media",
            "filter_media",
            "sort_media",
            "show_history",
            "genre_menu",
            "append_favorite",
            "show_media_favorite",
            "hapus_media_dari_favorite",
            "profile_menu",
            "show_media_detail",
        ]

        with ExitStack() as stack:
            mocks = {
                name: stack.enter_context(mock.patch.object(app, name))
                for name in names
            }
            mocks["profile_menu"].return_value = user
            _, output = run_cli(
                app.main_menu,
                user,
                inputs=[str(choice) for choice in range(1, 18)],
            )

        for name in names:
            with self.subTest(feature=name):
                mocks[name].assert_called_once()
        self.assertIn("Logout berhasil.", output)

    def test_main_menu_rejects_invalid_choice(self):
        user = {"user_id": 1, "name": "Budi"}
        _, output = run_cli(app.main_menu, user, inputs=["salah", "17"])

        self.assertIn("Pilihan tidak valid.", output)
        self.assertIn("Logout berhasil.", output)


class GuestMenuTests(DatabaseTestCase):
    def test_guest_menu_shows_dashboard_and_exits(self):
        _, output = run_cli(app.guest_menu, inputs=["1", "15"])

        self.assertIn("Dashboard (Mode Guest)", output)
        self.assertIn("Total media: 0", output)
        self.assertIn("Ingin Dinikmati: 0", output)
        self.assertIn("Sedang Dinikmati: 0", output)
        self.assertIn("Ditunda: 0", output)
        self.assertIn("Selesai: 0", output)
        self.assertIn("Keluar dari Mode Guest.", output)

    def test_guest_menu_restricted_feature_returns_to_guest_dashboard(self):
        _, output = run_cli(app.guest_menu, inputs=["2", "2", "15"])

        self.assertIn("Fitur ini hanya tersedia untuk pengguna yang sudah Login.", output)
        self.assertIn("Keluar dari Mode Guest.", output)

    def test_guest_menu_restricted_feature_can_go_to_login(self):
        _, output = run_cli(app.guest_menu, inputs=["2", "1"])

        self.assertIn("Fitur ini hanya tersedia untuk pengguna yang sudah Login.", output)
        self.assertNotIn("Keluar dari Mode Guest.", output)

    def test_guest_menu_rejects_invalid_choice(self):
        _, output = run_cli(app.guest_menu, inputs=["salah", "15"])

        self.assertIn("Pilihan tidak valid.", output)


class GenreMenuTests(DatabaseTestCase):
    def test_genre_menu_dispatches_each_choice(self):
        with ExitStack() as stack:
            show = stack.enter_context(mock.patch.object(app, "show_genres"))
            add = stack.enter_context(mock.patch.object(app, "add_genre"))
            delete = stack.enter_context(mock.patch.object(app, "delete_genre"))
            _, output = run_cli(app.genre_menu, inputs=["1", "2", "3", "4"])

        show.assert_called_once()
        add.assert_called_once()
        delete.assert_called_once()
        self.assertIn("Kelola Genre", output)

    def test_genre_menu_rejects_invalid_choice(self):
        _, output = run_cli(app.genre_menu, inputs=["x", "4"])

        self.assertIn("Pilihan tidak valid.", output)


class ProfileMenuTests(DatabaseTestCase):
    def test_profile_menu_dispatches_edit_and_change_password(self):
        user = {"user_id": 1, "name": "Budi"}
        updated = {"user_id": 1, "name": "Budi Baru"}

        with ExitStack() as stack:
            show = stack.enter_context(mock.patch.object(app, "show_profile"))
            edit = stack.enter_context(mock.patch.object(app, "edit_profile"))
            change = stack.enter_context(mock.patch.object(app, "change_password"))
            edit.return_value = updated
            result, output = run_cli(
                app.profile_menu,
                user,
                inputs=["1", "2", "0"],
            )

        self.assertEqual(show.call_count, 3)
        edit.assert_called_once_with(user)
        change.assert_called_once_with(updated)
        self.assertIs(result, updated)
        self.assertIn("Ubah Profil", output)

    def test_profile_menu_rejects_invalid_choice(self):
        user = {"user_id": 1, "name": "Budi"}
        with mock.patch.object(app, "show_profile"):
            _, output = run_cli(app.profile_menu, user, inputs=["x", "0"])

        self.assertIn("Pilihan tidak valid.", output)


class LoginMenuTests(DatabaseTestCase):
    def test_login_menu_dispatches_register_login_guest_and_exit(self):
        user = {"user_id": 1, "name": "Budi"}
        with ExitStack() as stack:
            register = stack.enter_context(mock.patch.object(app, "register"))
            login = stack.enter_context(mock.patch.object(app, "login"))
            main_menu = stack.enter_context(mock.patch.object(app, "main_menu"))
            guest_login = stack.enter_context(mock.patch.object(app, "guest_login"))
            guest_menu = stack.enter_context(mock.patch.object(app, "guest_menu"))
            login.side_effect = [user, None]

            _, output = run_cli(
                app.login_menu,
                inputs=["1", "2", "2", "3", "4"],
            )

        register.assert_called_once()
        self.assertEqual(login.call_count, 2)
        main_menu.assert_called_once_with(user)
        guest_login.assert_called_once()
        guest_menu.assert_called_once()
        self.assertIn("Terima kasih!", output)

    def test_login_menu_skips_main_menu_when_login_fails(self):
        with ExitStack() as stack:
            login = stack.enter_context(mock.patch.object(app, "login"))
            main_menu = stack.enter_context(mock.patch.object(app, "main_menu"))
            login.return_value = None

            run_cli(app.login_menu, inputs=["2", "4"])

        main_menu.assert_not_called()

    def test_login_menu_rejects_invalid_choice(self):
        _, output = run_cli(app.login_menu, inputs=["x", "4"])

        self.assertIn("Pilihan tidak valid.", output)


class MainFunctionTests(DatabaseTestCase):
    def test_main_creates_tables_then_opens_login_menu(self):
        with ExitStack() as stack:
            create_tables = stack.enter_context(mock.patch.object(app, "create_tables"))
            login_menu = stack.enter_context(mock.patch.object(app, "login_menu"))

            app.main()

        create_tables.assert_called_once()
        login_menu.assert_called_once()

    def test_main_handles_database_error(self):
        with ExitStack() as stack:
            create_tables = stack.enter_context(mock.patch.object(app, "create_tables"))
            login_menu = stack.enter_context(mock.patch.object(app, "login_menu"))
            create_tables.side_effect = sqlite3.Error("boom")

            _, output = run_cli(app.main)

        self.assertIn("Database error: boom", output)
        login_menu.assert_not_called()
