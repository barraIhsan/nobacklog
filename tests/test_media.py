"""Test untuk fitur media.

Mencakup tambah, ubah, hapus, catat progres, dan favorite.
"""

from genres import get_genre_names
from media import (
    add_media,
    append_favorite,
    delete_media,
    edit_media,
    hapus_media_dari_favorite,
    log_progress,
)

from .support import DatabaseTestCase, run_cli
import re

# Tambahkan fungsi bantuan ini di dalam file test_auth.py
def strip_ansi(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)



class AddMediaTests(DatabaseTestCase):
    """Menguji penambahan media baru."""
    def test_add_media_saves_media_list_and_genres(self):
        user_id = self.create_user()
        action = self.create_genre("Action")
        drama = self.create_genre("Drama")

        _, output = run_cli(
            add_media,
            user_id,
            inputs=[
                "Buku A",
                "1",
                "Deskripsi buku",
                "Sudah rilis",
                "100",
                "halaman",
                "2024-01-01",
                "2",
                "3",
                "Catatan",
                "1,2",
            ],
        )
        clean_output = strip_ansi(output)
        self.assertIn("Media 'Buku A' berhasil ditambahkan.", clean_output)
        media = self.fetch_one("SELECT * FROM media WHERE title = ?", ("Buku A",))
        self.assertIsNotNone(media)
        self.assertEqual(media["media_type"], "Buku")
        self.assertEqual(media["description"], "Deskripsi buku")
        self.assertEqual(media["release_status"], "Sudah rilis")
        self.assertEqual(media["total_progress"], 100)
        self.assertEqual(media["progress_unit"], "halaman")
        self.assertEqual(media["release_date"], "2024-01-01")

        item = self.fetch_one("SELECT * FROM media_list WHERE media_id = ?", (media["media_id"],))
        self.assertEqual(item["user_id"], user_id)
        self.assertEqual(item["status"], "Sedang Dinikmati")
        self.assertEqual(item["priority"], "Tinggi")
        self.assertEqual(item["current_progress"], 0)
        self.assertEqual(item["notes"], "Catatan")
        self.assertIsNone(item["completed_at"])
        self.assertEqual(get_genre_names(media["media_id"]), ["Action", "Drama"])
        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM media_genre")["total"], 2
        )
        self.assertIsNotNone(action)
        self.assertIsNotNone(drama)

    def test_add_media_allows_empty_optional_fields(self):
        user_id = self.create_user()
        _, output = run_cli(
            add_media,
            user_id,
            inputs=["Film B", "4", "", "", "", "", "", "1", "1", ""],
        )
        clean_output = strip_ansi(output)
        self.assertIn("Media 'Film B' berhasil ditambahkan.", clean_output)
        media = self.fetch_one("SELECT * FROM media WHERE title = ?", ("Film B",))
        self.assertEqual(media["media_type"], "Film")
        self.assertEqual(media["description"], "")
        self.assertEqual(media["release_status"], "")
        self.assertIsNone(media["total_progress"])
        self.assertEqual(media["progress_unit"], "")
        self.assertEqual(media["release_date"], "")

    def test_add_media_requires_title(self):
        user_id = self.create_user()
        _, output = run_cli(add_media, user_id, inputs=[""])

        self.assertIn("Judul wajib diisi.", output)
        self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM media")["total"], 0)
        self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM media_list")["total"], 0)

    def test_add_media_marks_completed_at_when_status_is_selesai(self):
        user_id = self.create_user()
        _, _ = run_cli(
            add_media,
            user_id,
            inputs=["Buku Selesai", "1", "", "", "", "", "", "4", "2", ""],
        )

        item = self.fetch_one("SELECT * FROM media_list WHERE user_id = ?", (user_id,))
        self.assertEqual(item["status"], "Selesai")
        self.assertIsNotNone(item["completed_at"])


class EditMediaTests(DatabaseTestCase):
    """Menguji perubahan data media."""
    def test_edit_media_updates_fields(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(
            user_id,
            title="Judul Lama",
            status="Ingin Dinikmati",
            priority="Rendah",
            notes="Lama",
        )

        _, output = run_cli(
            edit_media,
            user_id,
            inputs=[str(list_id), "Judul Baru", "3", "2", "8.5", "Catatan Baru", "n"],
        )

        self.assertIn("Media berhasil diubah.", output)
        media = self.fetch_one("SELECT title FROM media WHERE media_id = ?", (media_id,))
        self.assertEqual(media["title"], "Judul Baru")
        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["status"], "Ditunda")
        self.assertEqual(item["priority"], "Sedang")
        self.assertEqual(item["score"], 8.5)
        self.assertEqual(item["notes"], "Catatan Baru")
        self.assertIsNone(item["completed_at"])

    def test_edit_media_keeps_values_when_input_is_empty(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(
            user_id,
            title="Tetap",
            status="Sedang Dinikmati",
            priority="Tinggi",
            score=7.5,
            notes="Tetap",
        )

        _, _ = run_cli(
            edit_media,
            user_id,
            inputs=[str(list_id), "", "", "", "", "", "n"],
        )

        item = self.fetch_one(
            "SELECT media_list.*, media.title FROM media_list JOIN media ON media_list.media_id = media.media_id WHERE list_id = ?",
            (list_id,),
        )
        self.assertEqual(item["title"], "Tetap")
        self.assertEqual(item["status"], "Sedang Dinikmati")
        self.assertEqual(item["priority"], "Tinggi")
        self.assertEqual(item["score"], 7.5)
        self.assertEqual(item["notes"], "Tetap")

    def test_edit_media_sets_completed_at_when_finished(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(user_id, status="Sedang Dinikmati")

        run_cli(edit_media, user_id, inputs=[str(list_id), "", "4", "", "", "", "n"])

        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["status"], "Selesai")
        self.assertIsNotNone(item["completed_at"])

    def test_edit_media_clears_completed_at_when_status_changes(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(
            user_id,
            status="Selesai",
            completed_at="2024-01-01 00:00:00",
        )

        run_cli(edit_media, user_id, inputs=[str(list_id), "", "1", "", "", "", "n"])

        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["status"], "Ingin Dinikmati")
        self.assertIsNone(item["completed_at"])

    def test_edit_media_replaces_genres(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(user_id)
        action = self.create_genre("Action")
        drama = self.create_genre("Drama")
        self.link_genres(media_id, [action])

        run_cli(edit_media, user_id, inputs=[str(list_id), "", "", "", "", "", "y", "2"])

        self.assertEqual(get_genre_names(media_id), ["Drama"])

    def test_edit_media_when_not_found(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Media lain")
        _, output = run_cli(edit_media, user_id, inputs=["999"])

        self.assertIn("Media tidak ditemukan.", output)

    def test_edit_media_when_id_is_empty(self):
        user_id = self.create_user()
        _, output = run_cli(edit_media, user_id, inputs=[""])

        self.assertNotIn("Media tidak ditemukan.", output)

    def test_edit_media_cannot_edit_other_users_media(self):
        owner = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        list_id, _ = self.create_media(owner)
        self.create_media(other, title="Media Siti")

        _, output = run_cli(edit_media, other, inputs=[str(list_id)])

        self.assertIn("Media tidak ditemukan.", output)


class DeleteMediaTests(DatabaseTestCase):
    """Menguji penghapusan media."""
    def test_delete_media_removes_list_and_orphan_media(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(user_id)

        _, output = run_cli(delete_media, user_id, inputs=[str(list_id), "y"])

        self.assertIn("Media berhasil dihapus.", output)
        self.assertIsNone(
            self.fetch_one("SELECT list_id FROM media_list WHERE list_id = ?", (list_id,))
        )
        self.assertIsNone(
            self.fetch_one("SELECT media_id FROM media WHERE media_id = ?", (media_id,))
        )

    def test_delete_media_keeps_shared_media(self):
        owner = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        list_id, media_id = self.create_media(owner)
        self.create_media(other, media_id=media_id)

        run_cli(delete_media, owner, inputs=[str(list_id), "y"])

        self.assertIsNotNone(
            self.fetch_one("SELECT media_id FROM media WHERE media_id = ?", (media_id,))
        )
        remaining = self.fetch_all("SELECT * FROM media_list WHERE media_id = ?", (media_id,))
        self.assertEqual(len(remaining), 1)
        self.assertEqual(remaining[0]["user_id"], other)

    def test_delete_media_can_be_cancelled(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(user_id)

        _, output = run_cli(delete_media, user_id, inputs=[str(list_id), "n"])

        self.assertIn("Dibatalkan.", output)
        self.assertIsNotNone(
            self.fetch_one("SELECT list_id FROM media_list WHERE list_id = ?", (list_id,))
        )
        self.assertIsNotNone(
            self.fetch_one("SELECT media_id FROM media WHERE media_id = ?", (media_id,))
        )

    def test_delete_media_when_not_found(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Media lain")
        _, output = run_cli(delete_media, user_id, inputs=["999"])

        self.assertIn("Media tidak ditemukan.", output)

    def test_delete_media_when_id_is_empty(self):
        user_id = self.create_user()
        _, output = run_cli(delete_media, user_id, inputs=[""])

        self.assertNotIn("Media tidak ditemukan.", output)

    def test_delete_media_cannot_delete_other_users_media(self):
        owner = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        list_id, _ = self.create_media(owner)
        self.create_media(other, title="Media Siti")

        _, output = run_cli(delete_media, other, inputs=[str(list_id), "y"])

        self.assertIn("Media tidak ditemukan.", output)
        self.assertIsNotNone(
            self.fetch_one("SELECT list_id FROM media_list WHERE list_id = ?", (list_id,))
        )


class LogProgressTests(DatabaseTestCase):
    """Menguji pencatatan progres dan riwayatnya."""
    def test_log_progress_saves_history_and_current_progress(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(
            user_id,
            title="Buku",
            status="Sedang Dinikmati",
            total_progress=100,
            progress_unit="halaman",
        )

        _, output = run_cli(log_progress, user_id, inputs=[str(list_id), "40"])

        self.assertIn("Progres berhasil disimpan.", output)
        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["current_progress"], 40)
        self.assertEqual(item["status"], "Sedang Dinikmati")
        history = self.fetch_all("SELECT * FROM progress_history WHERE list_id = ?", (list_id,))
        self.assertEqual([row["progress_value"] for row in history], [40])

    def test_log_progress_marks_media_selesai_when_target_reached(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(
            user_id,
            status="Sedang Dinikmati",
            total_progress=100,
            progress_unit="halaman",
        )

        _, output = run_cli(log_progress, user_id, inputs=[str(list_id), "100"])

        self.assertIn("Media ditandai Selesai.", output)
        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["status"], "Selesai")
        self.assertEqual(item["current_progress"], 100)
        self.assertIsNotNone(item["completed_at"])

    def test_log_progress_marks_media_selesai_when_target_exceeded(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(user_id, total_progress=100)

        run_cli(log_progress, user_id, inputs=[str(list_id), "150"])

        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["status"], "Selesai")

    def test_log_progress_without_target_does_not_auto_complete(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(user_id, status="Sedang Dinikmati", total_progress=None)

        _, output = run_cli(log_progress, user_id, inputs=[str(list_id), "5"])

        self.assertIn("Progres berhasil disimpan.", output)
        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["current_progress"], 5)
        self.assertEqual(item["status"], "Sedang Dinikmati")

    def test_log_progress_can_be_skipped(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(user_id, current_progress=10, total_progress=100)

        _, output = run_cli(log_progress, user_id, inputs=[str(list_id), ""])

        self.assertIn("Progres tidak diubah.", output)
        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["current_progress"], 10)
        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM progress_history")["total"], 0
        )

    def test_log_progress_when_not_found(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Media lain")
        _, output = run_cli(log_progress, user_id, inputs=["999"])

        self.assertIn("Media tidak ditemukan.", output)

    def test_log_progress_cannot_change_other_users_media(self):
        owner = self.create_user()
        other = self.create_user(username="siti", name="Siti", email="siti@example.com")
        list_id, _ = self.create_media(owner)
        self.create_media(other, title="Media Siti")

        _, output = run_cli(log_progress, other, inputs=[str(list_id), "50"])

        self.assertIn("Media tidak ditemukan.", output)
        item = self.fetch_one("SELECT * FROM media_list WHERE list_id = ?", (list_id,))
        self.assertEqual(item["current_progress"], 0)


class AppendFavoriteTests(DatabaseTestCase):
    """Menguji penambahan media ke favorite."""
    def test_append_favorite_marks_media_as_favorite(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(user_id)

        _, output = run_cli(append_favorite, user_id, inputs=[str(list_id)])

        self.assertIn("berhasil ditambahkan ke favorite", output)
        media = self.fetch_one("SELECT is_favorite FROM media WHERE media_id = ?", (media_id,))
        self.assertEqual(media["is_favorite"], 1)

    def test_append_favorite_when_not_found(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Media lain")
        _, output = run_cli(append_favorite, user_id, inputs=["999"])

        self.assertIn("Media tidak ditemukan.", output)


class RemoveFavoriteTests(DatabaseTestCase):
    """Menguji penghapusan media dari favorite."""
    def test_remove_favorite_unmarks_media(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(user_id, is_favorite=1)

        _, output = run_cli(hapus_media_dari_favorite, user_id, inputs=[str(list_id)])

        self.assertIn("berhasil dihapus dari favorite", output)
        media = self.fetch_one("SELECT is_favorite FROM media WHERE media_id = ?", (media_id,))
        self.assertEqual(media["is_favorite"], 0)

    def test_remove_favorite_when_not_found(self):
        user_id = self.create_user()
        self.create_media(user_id, title="Media lain")
        _, output = run_cli(hapus_media_dari_favorite, user_id, inputs=["999"])

        self.assertIn("Media tidak ditemukan.", output)
