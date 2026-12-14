"""Test untuk fitur backlog.

Mencakup daftar media, dashboard, riwayat, pencarian, filter,
urutan prioritas, favorite, dan detail media.
"""

from backlog import (
    filter_media,
    search_media,
    show_backlog,
    show_dashboard,
    show_history,
    show_media_detail,
    show_media_favorite,
    sort_media,
)

from .support import DatabaseTestCase, run_cli

import re

# Tambahkan fungsi bantuan ini di dalam file test_auth.py
def strip_ansi(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)



class ShowBacklogTests(DatabaseTestCase):
    """Menguji daftar media, pencarian, filter, dan urutan prioritas."""
    def test_show_backlog_when_empty(self):
        user_id = self.create_user()
        _, output = run_cli(show_backlog, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Belum ada media yang cocok.", clean_output)

    def test_show_backlog_prints_media_details(self):
        user_id = self.create_user()
        _, media_id = self.create_media(
            user_id,
            title="Buku Satu",
            media_type="Buku",
            status="Sedang Dinikmati",
            priority="Tinggi",
            current_progress=40,
            total_progress=100,
            progress_unit="halaman",
            score=8.0,
            notes="Bagus",
        )
        action = self.create_genre("Action")
        self.link_genres(media_id, [action])

        _, output = run_cli(show_backlog, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Daftar Media", clean_output)
        self.assertIn("Buku Satu (Buku)", clean_output)
        self.assertIn("Status    : Sedang Dinikmati", clean_output)
        self.assertIn("Prioritas : Tinggi", clean_output)
        self.assertIn("Genre     : Action", clean_output)
        self.assertIn("Progres   : 40/100 halaman", clean_output)
        self.assertIn("Skor      : 8.0", clean_output)
        self.assertIn("Catatan   : Bagus", clean_output)

    def test_show_backlog_hides_optional_fields_when_empty(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Minimal", total_progress=None, progress_unit=None)

        _, output = run_cli(show_backlog, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Minimal (Buku)",clean_output)
        self.assertIn("Progres   : 0/-", clean_output)
        self.assertNotIn("Skor", clean_output)
        self.assertNotIn("Catatan", clean_output)
        self.assertNotIn("Genre", clean_output)

    def test_show_backlog_filters_by_keyword_case_insensitive(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu")
        self.create_media(user_id, title="Film Dua", media_type="Film")

        _, output = run_cli(show_backlog, user_id, keyword="buku")

        clean_output = strip_ansi(output)
        self.assertIn("Buku Satu", clean_output)
        self.assertNotIn("Film Dua", clean_output)

    def test_show_backlog_filters_by_media_type(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu", media_type="Buku")
        self.create_media(user_id, title="Film Dua", media_type="Film")

        _, output = run_cli(show_backlog, user_id, media_type="Film")
        clean_output = strip_ansi(output)
        self.assertIn("Film Dua", clean_output)
        self.assertNotIn("Buku Satu", clean_output)

    def test_show_backlog_filters_by_status(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu", status="Ingin Dinikmati")
        self.create_media(user_id, title="Film Dua", media_type="Film", status="Selesai")

        _, output = run_cli(show_backlog, user_id, status="Selesai")
        clean_output = strip_ansi(output)
        self.assertIn("Film Dua", clean_output)
        self.assertNotIn("Buku Satu", clean_output)

    def test_show_backlog_reports_no_match_for_combined_filters(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu", status="Ingin Dinikmati")

        _, output = run_cli(show_backlog, user_id, keyword="buku", status="Selesai")
        clean_output = strip_ansi(output)
        self.assertIn("Belum ada media yang cocok.", clean_output)

    def test_show_backlog_sorts_priority_ascending(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Item A", priority="Tinggi")
        self.create_media(user_id, title="Item B", priority="Rendah")
        self.create_media(user_id, title="Item C", priority="Sedang")

        _, output = run_cli(show_backlog, user_id, priority_order="asc")

        self.assertLess(output.index("Item B"), output.index("Item C"))
        self.assertLess(output.index("Item C"), output.index("Item A"))

    def test_show_backlog_sorts_priority_descending(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Item A", priority="Tinggi")
        self.create_media(user_id, title="Item B", priority="Rendah")
        self.create_media(user_id, title="Item C", priority="Sedang")

        _, output = run_cli(show_backlog, user_id, priority_order="desc")

        self.assertLess(output.index("Item A"), output.index("Item C"))
        self.assertLess(output.index("Item C"), output.index("Item B"))

    def test_show_backlog_puts_unknown_priority_last(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Tanpa", priority=None)
        self.create_media(user_id, title="Item A", priority="Tinggi")

        _, output = run_cli(show_backlog, user_id, priority_order="desc")

        self.assertLess(output.index("Item A"), output.index("Tanpa"))


class ShowDashboardTests(DatabaseTestCase):
    """Menguji ringkasan jumlah media per status."""
    def test_show_dashboard_counts_statuses_for_current_user(self):
        user_id = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        self.create_media(user_id, status="Selesai")
        self.create_media(user_id, status="Selesai")
        self.create_media(user_id, status="Ingin Dinikmati")
        self.create_media(other, status="Ditunda")

        _, output = run_cli(show_dashboard, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Total media: 3", clean_output)
        self.assertIn("Ingin Dinikmati: 1", clean_output)
        self.assertIn("Sedang Dinikmati: 0", clean_output)
        self.assertIn("Ditunda: 0", clean_output)
        self.assertIn("Selesai: 2", clean_output)

    def test_show_dashboard_with_no_media(self):
        user_id = self.create_user()

        _, output = run_cli(show_dashboard, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Total media: 0", clean_output)
        self.assertIn("Selesai: 0", clean_output)


class ShowHistoryTests(DatabaseTestCase):
    """Menguji riwayat media yang sudah selesai."""
    def test_show_history_lists_only_completed_media_for_current_user(self):
        user_id = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        self.create_media(
            user_id,
            title="Selesai A",
            status="Selesai",
            completed_at="2024-02-01 10:00:00",
        )
        self.create_media(user_id, title="Belum Selesai", status="Sedang Dinikmati")
        self.create_media(
            other,
            title="Punya Orang Lain",
            status="Selesai",
            completed_at="2024-03-01 10:00:00",
        )

        _, output = run_cli(show_history, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Riwayat Selesai", clean_output)
        self.assertIn("Selesai A", clean_output)
        self.assertIn("2024-02-01 10:00:00", clean_output)
        self.assertNotIn("Belum Selesai", clean_output)
        self.assertNotIn("Punya Orang Lain", clean_output)

    def test_show_history_when_empty(self):
        user_id = self.create_user()
        _, output = run_cli(show_history, user_id)


        clean_output = strip_ansi(output)
        self.assertIn("Belum ada media yang selesai.", clean_output)


class SearchMediaTests(DatabaseTestCase):
    """Menguji menu pencarian media."""
    def test_search_media_filters_by_input_keyword(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu")
        self.create_media(user_id, title="Film Dua", media_type="Film")

        _, output = run_cli(search_media, user_id, inputs=["dua"])
        clean_output = output
        self.assertIn("Film Dua", clean_output)
        self.assertNotIn("Buku Satu", clean_output)


class FilterMediaTests(DatabaseTestCase):
    """Menguji menu filter media."""
    def test_filter_media_shows_all_when_both_choose_semua(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu", status="Ingin Dinikmati")
        self.create_media(user_id, title="Film Dua", media_type="Film", status="Selesai")

        _, output = run_cli(filter_media, user_id, inputs=["1", "1"])
        clean_output = strip_ansi(output)
        self.assertIn("Buku Satu", clean_output)
        self.assertIn("Film Dua", clean_output)

    def test_filter_media_filters_by_type(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu")
        self.create_media(user_id, title="Film Dua", media_type="Film")

        _, output = run_cli(filter_media, user_id, inputs=["2", "1"])
        clean_output = strip_ansi(output)
        self.assertIn("Buku Satu", clean_output)
        self.assertNotIn("Film Dua", clean_output)

    def test_filter_media_filters_by_status(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Buku Satu", status="Ingin Dinikmati")
        self.create_media(user_id, title="Film Dua", media_type="Film", status="Selesai")

        _, output = run_cli(filter_media, user_id, inputs=["1", "5"])
        clean_output = strip_ansi(output)
        self.assertIn("Film Dua", clean_output)
        self.assertNotIn("Buku Satu", clean_output)


class SortMediaTests(DatabaseTestCase):
    """Menguji menu urutan prioritas."""
    def test_sort_media_can_sort_descending(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Item A", priority="Tinggi")
        self.create_media(user_id, title="Item B", priority="Rendah")

        _, output = run_cli(sort_media, user_id, inputs=["1"])

        self.assertLess(output.index("Item A"), output.index("Item B"))

    def test_sort_media_can_sort_ascending(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Item A", priority="Tinggi")
        self.create_media(user_id, title="Item B", priority="Rendah")

        _, output = run_cli(sort_media, user_id, inputs=["2"])

        self.assertLess(output.index("Item B"), output.index("Item A"))

    def test_sort_media_rejects_invalid_choice(self):
        user_id = self.create_user()
        _, output = run_cli(sort_media, user_id, inputs=["3"])
        clean_output = strip_ansi(output)
        self.assertIn("Pilihan tidak valid.", clean_output)


class ShowMediaFavoriteTests(DatabaseTestCase):
    """Menguji daftar media favorite."""
    def test_show_media_favorite_lists_only_favorites(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(user_id, title="Favorit", is_favorite=1)
        self.create_media(user_id, title="Biasa", is_favorite=0)

        _, output = run_cli(show_media_favorite, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("=== Daftar Media Favorite ===", clean_output)
        self.assertIn(f"[{list_id}] Favorit (Buku)", clean_output)
        self.assertNotIn("Biasa", clean_output)

    def test_show_media_favorite_when_empty(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Biasa", is_favorite=0)

        _, output = run_cli(show_media_favorite, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Belum ada media favorite.", clean_output)


class ShowMediaDetailTests(DatabaseTestCase):
    """Menguji halaman detail media dan riwayat progres."""
    def test_show_media_detail_prints_full_details_and_history(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(
            user_id,
            title="Detail Buku",
            media_type="Buku",
            status="Sedang Dinikmati",
            priority="Tinggi",
            current_progress=40,
            total_progress=100,
            progress_unit="halaman",
            score=8.5,
            notes="Catatan",
            description="Deskripsi",
            release_status="Sudah rilis",
            release_date="2024-01-01",
            is_favorite=1,
        )
        action = self.create_genre("Action")
        drama = self.create_genre("Drama")
        self.link_genres(media_id, [drama, action])
        self.add_progress_history(list_id, 10)
        self.add_progress_history(list_id, 40)

        _, output = run_cli(show_media_detail, user_id, inputs=[str(list_id)])
        clean_output = strip_ansi(output)
        self.assertIn("Detail Media: Detail Buku", clean_output)
        self.assertIn("Jenis Media    : Buku", clean_output)
        self.assertIn("Status         : Sedang Dinikmati", clean_output)
        self.assertIn("Prioritas      : Tinggi", clean_output)
        self.assertIn("Favorite       : Ya",clean_output)
        self.assertIn("Genre          : Action, Drama", clean_output)
        self.assertIn("Progres        : 40/100 halaman", clean_output)
        self.assertIn("Skor Pribadi   : 8.5", clean_output)
        self.assertIn("Status Rilis   : Sudah rilis", clean_output)
        self.assertIn("Tanggal Rilis  : 2024-01-01", clean_output)
        self.assertIn("Mulai          : -", clean_output)
        self.assertIn("Selesai        : -", clean_output)
        self.assertIn("Deskripsi      : Deskripsi", clean_output)
        self.assertIn("Catatan        : Catatan", clean_output)
        self.assertIn(": 10/100 halaman", clean_output)
        self.assertIn(": 40/100 halaman", clean_output)

    def test_show_media_detail_handles_missing_optional_fields(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(
            user_id,
            title="Minimal",
            priority=None,
            total_progress=None,
            progress_unit=None,
            is_favorite=0,
        )

        _, output = run_cli(show_media_detail, user_id, inputs=[str(list_id)])
        clean_output = strip_ansi(output)
        self.assertIn("Prioritas      : -", clean_output)
        self.assertIn("Favorite       : Tidak", clean_output)
        self.assertIn("Genre          : -", clean_output)
        self.assertIn("Progres        : 0/-", clean_output)
        self.assertIn("Skor Pribadi   : -", clean_output)
        self.assertIn("Deskripsi      : -", clean_output)
        self.assertIn("Catatan        : -", clean_output)
        self.assertIn("Belum ada riwayat perubahan progres.", clean_output)

    def test_show_media_detail_when_no_media(self):
        user_id = self.create_user()
        _, output = run_cli(show_media_detail, user_id)
        clean_output = strip_ansi(output)
        self.assertIn("Belum ada media di daftar backlog.", clean_output)

    def test_show_media_detail_rejects_non_number(self):
        user_id = self.create_user()
        self.create_media(user_id)

        _, output = run_cli(show_media_detail, user_id, inputs=["abc"])
        clean_output = strip_ansi(output)
        self.assertIn("Nomor media harus berupa angka.", clean_output)

    def test_show_media_detail_when_not_found(self):
        user_id = self.create_user()
        self.create_media(user_id)

        _, output = run_cli(show_media_detail, user_id, inputs=["999"])
        clean_output = strip_ansi(output)
        self.assertIn("Media tidak ditemukan.", clean_output)

    def test_show_media_detail_cannot_open_other_users_media(self):
        owner = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        list_id, _ = self.create_media(owner)
        self.create_media(other)

        _, output = run_cli(show_media_detail, other, inputs=[str(list_id)])
        clean_output = strip_ansi(output)
        self.assertIn("Media tidak ditemukan.", clean_output)
