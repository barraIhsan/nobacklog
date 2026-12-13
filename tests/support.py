"""Shared helpers for the NoBacklog unit tests."""

import io
import os
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

import database.connection as connection
from auth import hash_password
from database.connection import connect_db
from database.schema import create_tables


def run_cli(func, *args, inputs=(), **kwargs):
    """Run a CLI function with scripted input and capture its stdout."""
    output = io.StringIO()
    with mock.patch("builtins.input", side_effect=list(inputs)), redirect_stdout(output):
        result = func(*args, **kwargs)
    return result, output.getvalue()


class DatabaseTestCase(unittest.TestCase):
    """Give every test a fresh, isolated SQLite database."""

    def setUp(self):
        self._temp_dir = tempfile.mkdtemp(prefix="nobacklog-test-")
        self.db_path = os.path.join(self._temp_dir, "test.db")
        self._original_db_path = connection.DB_PATH
        connection.DB_PATH = self.db_path
        create_tables()

    def tearDown(self):
        connection.DB_PATH = self._original_db_path
        shutil.rmtree(self._temp_dir, ignore_errors=True)

    def fetch_one(self, sql, params=()):
        with connect_db() as db:
            return db.execute(sql, params).fetchone()

    def fetch_all(self, sql, params=()):
        with connect_db() as db:
            return db.execute(sql, params).fetchall()

    def create_user(self, username="budi", name="Budi", email="budi@example.com", password="rahasia"):
        with connect_db() as db:
            cursor = db.execute(
                "INSERT INTO user (username, name, email, password_hash) VALUES (?, ?, ?, ?)",
                (username, name, email, hash_password(password)),
            )
            return cursor.lastrowid

    def create_genre(self, name):
        with connect_db() as db:
            cursor = db.execute("INSERT INTO genre (genre_name) VALUES (?)", (name,))
            return cursor.lastrowid

    def create_media(
        self,
        user_id,
        title="Media",
        media_type="Buku",
        status="Ingin Dinikmati",
        priority="Sedang",
        current_progress=0,
        total_progress=None,
        progress_unit=None,
        score=None,
        notes=None,
        description=None,
        release_status=None,
        release_date=None,
        is_favorite=0,
        started_at=None,
        completed_at=None,
        media_id=None,
    ):
        with connect_db() as db:
            if media_id is None:
                cursor = db.execute(
                    """
                    INSERT INTO media
                        (title, media_type, description, release_status,
                         total_progress, progress_unit, release_date, is_favorite)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (title, media_type, description, release_status,
                     total_progress, progress_unit, release_date, is_favorite),
                )
                media_id = cursor.lastrowid

            cursor = db.execute(
                """
                INSERT INTO media_list
                    (user_id, media_id, status, priority, current_progress,
                     score, notes, started_at, completed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, media_id, status, priority, current_progress,
                 score, notes, started_at, completed_at),
            )
            return cursor.lastrowid, media_id

    def link_genres(self, media_id, genre_ids):
        with connect_db() as db:
            for genre_id in genre_ids:
                db.execute(
                    "INSERT INTO media_genre (media_id, genre_id) VALUES (?, ?)",
                    (media_id, genre_id),
                )

    def add_progress_history(self, list_id, value):
        with connect_db() as db:
            cursor = db.execute(
                "INSERT INTO progress_history (list_id, progress_value) VALUES (?, ?)",
                (list_id, value),
            )
            return cursor.lastrowid
