import sqlite3

# Database location
DB_PATH = "nobacklog.db"


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    # use column names to access instead of index
    connection.row_factory = sqlite3.Row
    # SQLite needs this turned on for foreign keys to work
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
