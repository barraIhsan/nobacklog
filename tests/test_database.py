"""Test untuk database.

Mencakup pembuatan tabel, aturan cascade, dan konfigurasi koneksi SQLite.
"""

import sqlite3

from database.connection import connect_db
from database.schema import create_tables

from .support import DatabaseTestCase


class SchemaTests(DatabaseTestCase):
    """Menguji pembuatan tabel dan aturan cascade."""
    def test_create_tables_creates_all_tables(self):
        create_tables()  # Aman dipanggil ulang karena memakai IF NOT EXISTS.

        rows = self.fetch_all(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
        names = {row["name"] for row in rows}
        self.assertTrue(
            {
                "user",
                "genre",
                "media",
                "media_list",
                "progress_history",
                "media_genre",
            }.issubset(names)
        )

    def test_deleting_user_cascades_to_media_list_and_history(self):
        user_id = self.create_user()
        list_id, _ = self.create_media(user_id)
        self.add_progress_history(list_id, 10)

        with connect_db() as db:
            db.execute("DELETE FROM user WHERE user_id = ?", (user_id,))

        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM media_list")["total"], 0
        )
        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM progress_history")["total"], 0
        )

    def test_deleting_media_cascades_to_media_list_genre_and_history(self):
        user_id = self.create_user()
        list_id, media_id = self.create_media(user_id)
        action = self.create_genre("Action")
        self.link_genres(media_id, [action])
        self.add_progress_history(list_id, 10)

        with connect_db() as db:
            db.execute("DELETE FROM media WHERE media_id = ?", (media_id,))

        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM media_list")["total"], 0
        )
        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM media_genre")["total"], 0
        )
        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM progress_history")["total"], 0
        )

    def test_deleting_genre_cascades_to_media_genre(self):
        user_id = self.create_user()
        _, media_id = self.create_media(user_id)
        action = self.create_genre("Action")
        self.link_genres(media_id, [action])

        with connect_db() as db:
            db.execute("DELETE FROM genre WHERE genre_id = ?", (action,))

        self.assertEqual(
            self.fetch_one("SELECT COUNT(*) AS total FROM media_genre")["total"], 0
        )


class ConnectionTests(DatabaseTestCase):
    """Menguji konfigurasi koneksi SQLite."""
    def test_connect_db_uses_row_factory(self):
        connection = connect_db()
        try:
            row = connection.execute("SELECT 1 AS value").fetchone()
        finally:
            connection.close()

        self.assertEqual(row["value"], 1)

    def test_connect_db_enables_foreign_keys(self):
        connection = connect_db()
        try:
            enabled = connection.execute("PRAGMA foreign_keys").fetchone()[0]
        finally:
            connection.close()

        self.assertEqual(enabled, 1)

    def test_connect_db_raises_for_invalid_query(self):
        connection = connect_db()
        try:
            with self.assertRaises(sqlite3.OperationalError):
                connection.execute("SELECT * FROM tabel_tidak_ada")
        finally:
            connection.close()
