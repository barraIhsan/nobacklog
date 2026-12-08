from database.connection import connect_db


def show_genres():
    with connect_db() as db:
        rows = db.execute(
            "SELECT genre_id, genre_name FROM genre ORDER BY genre_name"
        ).fetchall()

    if len(rows) == 0:
        print("\nBelum ada genre. Tambahkan genre dulu.")
        return

    print("\n=== Daftar Genre ===")
    for row in rows:
        print(f"[{row['genre_id']}] {row['genre_name']}")


def add_genre():
    print("\n=== Tambah Genre ===")
    name = input("Nama genre: ").strip()
    if name == "":
        print("Nama genre wajib diisi.")
        return

    with connect_db() as db:
        existing = db.execute(
            "SELECT genre_id FROM genre WHERE genre_name = ?",
            (name,),
        ).fetchone()

        if existing is not None:
            print("Genre sudah ada.")
            return

        db.execute("INSERT INTO genre (genre_name) VALUES (?)", (name,))

    print(f"Genre '{name}' berhasil ditambahkan.")


def get_genre_names(media_id):
    with connect_db() as db:
        rows = db.execute(
            """
            SELECT genre.genre_name
            FROM media_genre
            JOIN genre ON media_genre.genre_id = genre.genre_id
            WHERE media_genre.media_id = ?
            ORDER BY genre.genre_name
            """,
            (media_id,),
        ).fetchall()

    names = []
    for row in rows:
        names.append(row["genre_name"])
    return names


def choose_genres():
    with connect_db() as db:
        rows = db.execute(
            "SELECT genre_id, genre_name FROM genre ORDER BY genre_name"
        ).fetchall()

    if len(rows) == 0:
        print("Belum ada genre. Tambahkan genre lewat menu Kelola Genre.")
        return []

    print("Genre yang tersedia:")
    number = 1
    for row in rows:
        print(f"{number}. {row['genre_name']}")
        number = number + 1

    chosen = input("Pilih genre (pisahkan dengan koma, kosongkan jika tidak ada): ").strip()
    if chosen == "":
        return []

    genre_ids = []
    parts = chosen.split(",")
    for part in parts:
        part = part.strip()
        if part.isdigit():
            index = int(part) - 1
            if index >= 0 and index < len(rows):
                genre_id = rows[index]["genre_id"]
                if genre_id not in genre_ids:
                    genre_ids.append(genre_id)

    if len(genre_ids) == 0:
        print("Tidak ada genre yang dipilih.")

    return genre_ids


def replace_media_genres(media_id, genre_ids):
    with connect_db() as db:
        db.execute("DELETE FROM media_genre WHERE media_id = ?", (media_id,))

        for genre_id in genre_ids:
            db.execute(
                "INSERT INTO media_genre (media_id, genre_id) VALUES (?, ?)",
                (media_id, genre_id),
            )
