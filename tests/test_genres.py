"""Test untuk fitur genre.

Mencakup lihat, tambah, pilih, ganti relasi, dan hapus genre.
"""

from genres import (
    add_genre,
    choose_genres,
    delete_genre,
    get_genre_names,
    replace_media_genres,
    show_genres,
)

from .support import DatabaseTestCase, run_cli


class ShowGenresTests(DatabaseTestCase):
    """Menguji tampilan daftar genre."""
    def test_show_genres_when_empty(self):
        _, output = run_cli(show_genres)

        self.assertIn("Belum ada genre. Tambahkan genre dulu.", output)

    def test_show_genres_lists_genres_sorted_by_name(self):
        self.create_genre("Drama")
        self.create_genre("Action")
        _, output = run_cli(show_genres)

        self.assertIn("Daftar Genre", output)
        self.assertIn("Action", output)
        self.assertIn("Drama", output)
        self.assertLess(output.index("Action"), output.index("Drama"))


class AddGenreTests(DatabaseTestCase):
    """Menguji penambahan genre."""
    def test_add_genre_saves_new_genre(self):
        _, output = run_cli(add_genre, inputs=["Action"])

        self.assertIn("Genre 'Action' berhasil ditambahkan.", output)
        row = self.fetch_one("SELECT genre_name FROM genre WHERE genre_name = ?", ("Action",))
        self.assertIsNotNone(row)

    def test_add_genre_rejects_empty_name(self):
        _, output = run_cli(add_genre, inputs=[""])

        self.assertIn("Nama genre wajib diisi.", output)
        self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM genre")["total"], 0)

    def test_add_genre_rejects_duplicate(self):
        self.create_genre("Action")
        _, output = run_cli(add_genre, inputs=["Action"])

        self.assertIn("Genre sudah ada.", output)
        self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM genre")["total"], 1)


class GetGenreNamesTests(DatabaseTestCase):
    """Menguji pengambilan nama genre milik media."""
    def test_get_genre_names_returns_sorted_names(self):
        user_id = self.create_user()
        _, media_id = self.create_media(user_id)
        horror = self.create_genre("Horror")
        action = self.create_genre("Action")
        self.link_genres(media_id, [horror, action])

        self.assertEqual(get_genre_names(media_id), ["Action", "Horror"])

    def test_get_genre_names_returns_empty_list_without_genres(self):
        user_id = self.create_user()
        _, media_id = self.create_media(user_id)

        self.assertEqual(get_genre_names(media_id), [])


class ChooseGenresTests(DatabaseTestCase):
    """Menguji pemilihan genre saat menambah atau mengubah media."""
    def test_choose_genres_without_available_genres(self):
        result, output = run_cli(choose_genres)

        self.assertEqual(result, [])
        self.assertIn("Belum ada genre.", output)

    def test_choose_genres_returns_empty_when_input_is_empty(self):
        self.create_genre("Action")
        result, _ = run_cli(choose_genres, inputs=[""])

        self.assertEqual(result, [])

    def test_choose_genres_returns_selected_ids(self):
        self.create_genre("Action")
        self.create_genre("Drama")
        self.create_genre("Horror")
        rows = self.fetch_all("SELECT genre_id FROM genre ORDER BY genre_name")

        result, _ = run_cli(choose_genres, inputs=["2, 3"])

        self.assertEqual(result, [rows[1]["genre_id"], rows[2]["genre_id"]])

    def test_choose_genres_ignores_invalid_and_duplicate_numbers(self):
        self.create_genre("Action")
        self.create_genre("Drama")
        rows = self.fetch_all("SELECT genre_id FROM genre ORDER BY genre_name")

        result, _ = run_cli(choose_genres, inputs=["1, 1, 0, 99, abc"])

        self.assertEqual(result, [rows[0]["genre_id"]])

    def test_choose_genres_reports_when_nothing_valid_selected(self):
        self.create_genre("Action")
        result, output = run_cli(choose_genres, inputs=["0, abc"])

        self.assertEqual(result, [])
        self.assertIn("Tidak ada genre yang dipilih.", output)


class ReplaceMediaGenresTests(DatabaseTestCase):
    """Menguji penggantian relasi genre media."""
    def test_replace_media_genres_replaces_old_links(self):
        user_id = self.create_user()
        _, media_id = self.create_media(user_id)
        action = self.create_genre("Action")
        drama = self.create_genre("Drama")
        self.link_genres(media_id, [action, drama])

        replace_media_genres(media_id, [drama])

        self.assertEqual(get_genre_names(media_id), ["Drama"])

    def test_replace_media_genres_with_empty_list_removes_all(self):
        user_id = self.create_user()
        _, media_id = self.create_media(user_id)
        action = self.create_genre("Action")
        self.link_genres(media_id, [action])

        replace_media_genres(media_id, [])

        self.assertEqual(get_genre_names(media_id), [])


class DeleteGenreTests(DatabaseTestCase):
    """Menguji penghapusan genre."""
    def test_delete_genre_when_empty(self):
        _, output = run_cli(delete_genre)

        self.assertIn("Belum ada genre untuk dihapus.", output)

    def test_delete_genre_rejects_non_number(self):
        self.create_genre("Action")
        _, output = run_cli(delete_genre, inputs=["abc"])

        self.assertIn("Nomor genre harus berupa angka.", output)

    def test_delete_genre_when_not_found(self):
        self.create_genre("Action")
        _, output = run_cli(delete_genre, inputs=["99"])

        self.assertIn("Genre tidak ditemukan.", output)

    def test_delete_genre_can_be_cancelled(self):
        action = self.create_genre("Action")
        _, output = run_cli(delete_genre, inputs=[str(action), "n"])

        self.assertIn("Penghapusan dibatalkan.", output)
        self.assertIsNotNone(
            self.fetch_one("SELECT genre_id FROM genre WHERE genre_id = ?", (action,))
        )

    def test_delete_genre_removes_genre_and_media_links(self):
        user_id = self.create_user()
        _, media_id = self.create_media(user_id)
        action = self.create_genre("Action")
        drama = self.create_genre("Drama")
        self.link_genres(media_id, [action, drama])

        _, output = run_cli(delete_genre, inputs=[str(drama), "y"])

        self.assertIn("Genre 'Drama' berhasil dihapus.", output)
        self.assertIsNone(
            self.fetch_one("SELECT genre_id FROM genre WHERE genre_id = ?", (drama,))
        )
        self.assertEqual(get_genre_names(media_id), ["Action"])
