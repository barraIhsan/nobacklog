from database.connection import connect_db
from helpers import consoleTheme

def show_genres():
    with connect_db() as db:
        rows = db.execute(
            "SELECT genre_id, genre_name FROM genre ORDER BY genre_name"
        ).fetchall()

    if len(rows) == 0:
        print("\n[warn]Belum ada genre. Tambahkan genre dulu.[/warn]")
        return

    print("\n=== Daftar Genre ===")
    for row in rows:
        print(f"[{row['genre_id']}] {row['genre_name']}")


def add_genre():
    print("\n=== Tambah Genre ===")
    name = input("Nama genre: ").strip()
    if name == "":
        print("[warn]Nama genre wajib diisi.[/warn]")
        return

    with connect_db() as db:
        existing = db.execute(
            "SELECT genre_id FROM genre WHERE genre_name = ?",
            (name,),
        ).fetchone()

        if existing is not None:
            print("[warn]Genre sudah ada.[/warn]")
            return

        db.execute("INSERT INTO genre (genre_name) VALUES (?)", (name,))

    print(f"[success]Genre '{name}' berhasil ditambahkan.[/success]")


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
        print("[warn]Belum ada genre. Tambahkan genre lewat menu Kelola Genre.[/warn]")
        return []

    print("[success]Genre yang tersedia:[/success]")
    number = 1
    for row in rows:
        print(f"{number}. {row['genre_name']}")
        number = number + 1

    chosen = input("[warn]Pilih genre (pisahkan dengan koma, kosongkan jika tidak ada)[/warn]: ").strip()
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
        print("[warn]Tidak ada genre yang dipilih.[/warn]")

    return genre_ids


def replace_media_genres(media_id, genre_ids):
    with connect_db() as db:
        db.execute("DELETE FROM media_genre WHERE media_id = ?", (media_id,))

        for genre_id in genre_ids:
            db.execute(
                "INSERT INTO media_genre (media_id, genre_id) VALUES (?, ?)",
                (media_id, genre_id),
            )
def delete_genre():
    print("\n=== Hapus Genre ===")
    with connect_db() as db:
        rows = db.execute(
            "SELECT genre_id, genre_name FROM genre ORDER BY genre_name"
        ).fetchall()

    if len(rows) == 0:
        print("[warn]Belum ada genre untuk dihapus.[/warn]")
        return

    for row in rows:
        print(f"[{row['genre_id']}] {row['genre_name']}")

    genre_id = input("Masukkan nomor genre yang ingin dihapus: ").strip()
    if not genre_id.isdigit():
        print("[err]Nomor genre harus berupa angka.[/err]")
        return

    genre_id = int(genre_id)

    with connect_db() as db:
        db.execute("PRAGMA foreign_keys = ON")
        row = db.execute(
            "SELECT genre_name FROM genre WHERE genre_id = ?",
            (genre_id,),
        ).fetchone()

        if row is None:
            print("[warn]Genre tidak ditemukan.[/warn]")
            return

        confirm = input(f"[warn]Yakin hapus genre '{row['genre_name']}'? (y/n)[/warn]: ").strip().lower()
        if confirm != "y":
            print("[warn]Penghapusan dibatalkan.[/warn]")
            return

        db.execute("DELETE FROM genre WHERE genre_id = ?", (genre_id,))

    print(f"[err]Genre '{row['genre_name']}' berhasil dihapus.[/err]")

