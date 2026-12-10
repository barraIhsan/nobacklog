from database.connection import connect_db

# All tables are created from this one SQL block.
# "IF NOT EXISTS" means it is safe to run every time the app starts.
CREATE_TABLES_SQL = """
CREATE TABLE IF NOT EXISTS user (
    user_id       INTEGER PRIMARY KEY,
    username      TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS genre (
    genre_id   INTEGER PRIMARY KEY,
    genre_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS media (
    media_id       INTEGER PRIMARY KEY,
    title          TEXT NOT NULL,
    media_type     TEXT NOT NULL,
    description    TEXT,
    release_status TEXT,
    total_progress INTEGER,
    progress_unit  TEXT,
    release_date   TEXT,
    average_score  REAL,
    popularity     REAL,
    is_favorite    INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS media_list (
    list_id          INTEGER PRIMARY KEY,
    user_id          INTEGER NOT NULL,
    media_id         INTEGER NOT NULL,
    status           TEXT NOT NULL DEFAULT 'Ingin Dinikmati',
    priority         TEXT,
    current_progress INTEGER NOT NULL DEFAULT 0,
    score            REAL,
    notes            TEXT,
    started_at       TEXT,
    completed_at     TEXT,
    created_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user (user_id) ON DELETE CASCADE,
    FOREIGN KEY (media_id) REFERENCES media (media_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS progress_history (
    progress_id    INTEGER PRIMARY KEY,
    list_id        INTEGER NOT NULL,
    progress_value INTEGER NOT NULL,
    updated_at     TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (list_id) REFERENCES media_list (list_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS media_genre (
    media_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    PRIMARY KEY (media_id, genre_id),
    FOREIGN KEY (media_id) REFERENCES media (media_id) ON DELETE CASCADE,
    FOREIGN KEY (genre_id) REFERENCES genre (genre_id) ON DELETE CASCADE
);
"""


def create_tables():
    """Create all NoBacklog tables if they do not exist yet."""
    with connect_db() as db:
        # SQLite needs this turned on for every connection.
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(CREATE_TABLES_SQL)
