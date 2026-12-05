import sqlite3

# Database location
DB_PATH = "nobacklog.db"


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    # use column names to access instead of index
    connection.row_factory = sqlite3.Row

    return connection


def main():
    try:
        with connect_db() as db:
            print("Successfully connected to the database!")

    except sqlite3.Error as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    main()
