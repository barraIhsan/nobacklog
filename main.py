import sqlite3

from database.connection import connect_db


def main():
    try:
        with connect_db() as db:
            print("Successfully connected to the database!")

    except sqlite3.Error as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    main()
