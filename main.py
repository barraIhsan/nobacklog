import sqlite3

from database.schema import create_tables


def main():
    try:
        create_tables()
        print("Database is ready. Tables created successfully.")

    except sqlite3.Error as error:
        print(f"Database error: {error}")


if __name__ == "__main__":
    main()
