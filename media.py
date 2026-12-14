from constants import MEDIA_TYPES, PRIORITIES, STATUSES
from database.connection import connect_db
from genres import choose_genres, replace_media_genres
from helpers import consoleTheme
from helpers import (
    ask_number,
    ask_score_with_keep,
    choose_from_list,
    choose_option_with_keep,
    input_with_keep,
)


def show_media_id_list(user_id):
    """Tampilkan daftar media memakai ID yang dipakai semua menu."""
    with connect_db() as db:
        rows = db.execute(
            """
            SELECT media_list.list_id, media.title, media.media_type
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.user_id = ?
            ORDER BY media_list.updated_at DESC
            """,
            (user_id,),
        ).fetchall()

    if len(rows) == 0:
        consoleTheme.print("\n[warn]Belum ada media di daftar backlog.[/warn]")
        return False

    print("\n=== Daftar Media ===")
    for row in rows:
        print(f"[{row['list_id']}] {row['title']} ({row['media_type']})")
    return True


def ask_media_id(user_id, prompt):
    """Tampilkan daftar dulu, lalu minta ID yang sama seperti menu lainnya."""
    if not show_media_id_list(user_id):
        return None
    return ask_number(prompt)


def add_media(user_id):
    print("\n=== Tambah Media ===")
    title = input("Judul: ").strip()
    if title == "":
        consoleTheme.print("[warn]Judul wajib diisi.[/warn]")
        return

    media_type = choose_from_list("Jenis media:", MEDIA_TYPES)
    description = input("Deskripsi (boleh kosong): ").strip()
    release_status = input("Status rilis (contoh: Sudah rilis): ").strip()
    total_progress = ask_number("Total progres (kosongkan jika tidak ada): ")
    progress_unit = input("Satuan progres (contoh: halaman, episode, jam): ").strip()
    release_date = input("Tanggal rilis (YYYY-MM-DD, boleh kosong): ").strip()

    status = choose_from_list("Status:", STATUSES)
    priority = choose_from_list("Prioritas:", PRIORITIES)
    notes = input("Catatan (boleh kosong): ").strip()
    genre_ids = choose_genres()

    with connect_db() as db:
        cursor = db.execute(
            """
            INSERT INTO media
                (title, media_type, description, release_status,
                 total_progress, progress_unit, release_date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (title, media_type, description, release_status,
             total_progress, progress_unit, release_date),
        )
        media_id = cursor.lastrowid

        cursor = db.execute(
            """
            INSERT INTO media_list
                (user_id, media_id, status, priority, current_progress, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, media_id, status, priority, 0, notes),
        )
        list_id = cursor.lastrowid

        if status == "Selesai":
            db.execute(
                "UPDATE media_list SET completed_at = CURRENT_TIMESTAMP WHERE list_id = ?",
                (list_id,),
            )

    if len(genre_ids) > 0:
        replace_media_genres(media_id, genre_ids)

    consoleTheme.print(f"[success]Media '{title}' berhasil ditambahkan.[/success]")


def edit_media(user_id):
    print("\n=== Ubah Media ===")
    list_id = ask_media_id(user_id, "Masukkan ID media yang ingin diubah: ")
    if list_id is None:
        return

    genre_ids = None

    with connect_db() as db:
        item = db.execute(
            """
            SELECT media_list.*, media.title, media.description
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.list_id = ? AND media_list.user_id = ?
            """,
            (list_id, user_id),
        ).fetchone()

        if item is None:
            consoleTheme.print("[warn]Media tidak ditemukan.[/warn]")
            return

        print("Kosongkan input untuk mempertahankan nilai lama.")
        title = input_with_keep("Judul", item["title"])
        status = choose_option_with_keep("Status", STATUSES, item["status"])
        priority = choose_option_with_keep("Prioritas", PRIORITIES, item["priority"])
        score = ask_score_with_keep("Skor", item["score"])
        notes = input_with_keep("Catatan", item["notes"])

        change_genres = input("Ubah genre? (y/n): ").strip().lower()
        if change_genres == "y":
            genre_ids = choose_genres()

        db.execute(
            "UPDATE media SET title = ? WHERE media_id = ?",
            (title, item["media_id"]),
        )
        db.execute(
            """
            UPDATE media_list
            SET status = ?, priority = ?, score = ?, notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE list_id = ?
            """,
            (status, priority, score, notes, list_id),
        )

        if status == "Selesai":
            db.execute(
                "UPDATE media_list SET completed_at = CURRENT_TIMESTAMP WHERE list_id = ? AND completed_at IS NULL",
                (list_id,),
            )
        else:
            db.execute(
                "UPDATE media_list SET completed_at = NULL WHERE list_id = ?",
                (list_id,),
            )

    if genre_ids is not None:
        replace_media_genres(item["media_id"], genre_ids)

    consoleTheme.print("[success]Media berhasil diubah.[/success]")


def delete_media(user_id):
    consoleTheme.print("\n[warn]=== Hapus Media ===[/warn]")
    list_id = ask_media_id(user_id, "Masukkan ID media yang ingin dihapus: ")
    if list_id is None:
        return

    with connect_db() as db:
        item = db.execute(
            """
            SELECT media_list.media_id, media.title
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.list_id = ? AND media_list.user_id = ?
            """,
            (list_id, user_id),
        ).fetchone()

        if item is None:
            consoleTheme.print("[warn]Media tidak ditemukan.[/warn]")
            return

        confirm = input(f"Hapus '{item['title']}'? (y/n): ").strip().lower()
        if confirm != "y":
            consoleTheme.print("[warn]Dibatalkan.[/warn]")
            return

        db.execute(
            "DELETE FROM media_list WHERE list_id = ? AND user_id = ?",
            (list_id, user_id),
        )

        # Delete the media data too if no other user still uses it.
        check = db.execute(
            "SELECT COUNT(*) AS total FROM media_list WHERE media_id = ?",
            (item["media_id"],),
        ).fetchone()
        if check["total"] == 0:
            db.execute(
                "DELETE FROM media WHERE media_id = ?",
                (item["media_id"],),
            )

            consoleTheme.print("[err] Media berhasil dihapus. [/err]")


def log_progress(user_id):
    print("\n=== Catat Progres ===")
    list_id = ask_media_id(user_id, "Masukkan ID media: ")
    if list_id is None:
        return

    with connect_db() as db:
        item = db.execute(
            """
            SELECT media_list.*, media.title, media.total_progress, media.progress_unit
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.list_id = ? AND media_list.user_id = ?
            """,
            (list_id, user_id),
        ).fetchone()

        if item is None:
            consoleTheme.print("[warn]Media tidak ditemukan.[/warn]")
            return

        if item["total_progress"] is None:
            total_text = "-"
        else:
            total_text = str(item["total_progress"])

        consoleTheme.print(f"[warn]Media   : {item['title']}[/warn]")
        consoleTheme.print(f"[warn]Progres : {item['current_progress']}/{total_text} {item['progress_unit']}[/warn]")

        new_progress = ask_number("Progres baru: ")
        if new_progress is None:
            consoleTheme.print("[warn]Progres tidak diubah.[/warn]")
            return

        db.execute(
            "INSERT INTO progress_history (list_id, progress_value) VALUES (?, ?)",
            (list_id, new_progress),
        )
        db.execute(
            """
            UPDATE media_list
            SET current_progress = ?, updated_at = CURRENT_TIMESTAMP
            WHERE list_id = ?
            """,
            (new_progress, list_id),
        )

        # Mark as finished automatically when the target is reached.
        if item["total_progress"] is not None and new_progress >= item["total_progress"]:
            db.execute(
                """
                UPDATE media_list
                SET status = 'Selesai', completed_at = CURRENT_TIMESTAMP
                WHERE list_id = ?
                """,
                (list_id,),
            )
            consoleTheme.print("[success]Progres tersimpan. Media ditandai Selesai.[/success]")
        else:
            consoleTheme.print("[success]Progres berhasil disimpan.[/success]")

def append_favorite(user_id):
    consoleTheme.print("\n[success]=== Tambah Media ke Favorite ===[/success]")
    list_id = ask_media_id(user_id, "Masukkan ID media yang ingin ditambah ke favorite: ")
    if list_id is None:
        return

    with connect_db() as db:
        item = db.execute(
            """
            SELECT m.media_id, m.title
            FROM media m
            JOIN media_list ml ON m.media_id = ml.media_id
            WHERE ml.list_id = ? AND ml.user_id = ?
            """,
            (list_id, user_id)
        ).fetchone()

        if item is None:
            consoleTheme.print("[warn]Media tidak ditemukan.[/warn]")
            return

        db.execute(
            "UPDATE media SET is_favorite = 1 WHERE media_id = ?",
            (item["media_id"],),
        )

    consoleTheme.print(f"[success]Media '{item['title']}' dengan ID {list_id} berhasil ditambahkan ke favorite.[/success]")

def hapus_media_dari_favorite(user_id):
    consoleTheme.print("\n=== Hapus Media dari Favorite ===")
    list_id = ask_media_id(user_id, "Masukkan ID media yang ingin dihapus dari favorite: ")
    if list_id is None:
        return

    with connect_db() as db:
        item = db.execute(
            """
            SELECT m.media_id, m.title
            FROM media m
            JOIN media_list ml ON m.media_id = ml.media_id
            WHERE ml.list_id = ? AND ml.user_id = ?
            """,
            (list_id, user_id)
        ).fetchone()

        if item is None:
            consoleTheme.print("[warn]Media tidak ditemukan.[/warn]")
            return

        db.execute(
            "UPDATE media SET is_favorite = 0 WHERE media_id = ?",
            (item["media_id"],),
        )

    consoleTheme.print(f"[success]Media '{item['title']}' dengan ID {list_id} berhasil dihapus dari favorite.[/success]")