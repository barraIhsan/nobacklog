from database.connection import connect_db

MEDIA_TYPES = ["Buku", "Manga", "Anime", "Film", "Serial TV", "Game", "Musik"]
STATUSES = ["Ingin Dinikmati", "Sedang Dinikmati", "Ditunda", "Selesai"]
PRIORITIES = ["Rendah", "Sedang", "Tinggi"]


def choose_from_list(title, options):
    # Show a numbered list and return the chosen text.
    print(title)
    number = 1
    for option in options:
        print(f"{number}. {option}")
        number = number + 1

    while True:
        choice = input(f"Pilih (1-{len(options)}): ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if index >= 0 and index < len(options):
                return options[index]
        print("Pilihan tidak valid.")


def choose_option_with_keep(title, options, current):
    # Same as choose_from_list, but empty input keeps the old value.
    print(f"{title} (sekarang: {current})")
    number = 1
    for option in options:
        print(f"{number}. {option}")
        number = number + 1

    while True:
        choice = input("Pilih nomor (kosongkan untuk tetap): ").strip()
        if choice == "":
            return current
        if choice.isdigit():
            index = int(choice) - 1
            if index >= 0 and index < len(options):
                return options[index]
        print("Pilihan tidak valid.")


def ask_number(text):
    # Return a number, or None if the user leaves it empty.
    while True:
        value = input(text).strip()
        if value == "":
            return None
        if value.isdigit():
            return int(value)
        print("Masukkan angka yang benar.")


def ask_score_with_keep(text, current):
    if current is None:
        current_text = ""
    else:
        current_text = str(current)

    while True:
        value = input(f"{text} [{current_text}]: ").strip()
        if value == "":
            return current
        try:
            return float(value)
        except ValueError:
            print("Masukkan angka yang benar.")


def input_with_keep(text, current):
    if current is None:
        current = ""

    value = input(f"{text} [{current}]: ").strip()
    if value == "":
        return current
    return value


def add_media(user_id):
    print("\n=== Tambah Media ===")
    title = input("Judul: ").strip()
    if title == "":
        print("Judul wajib diisi.")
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

    print(f"Media '{title}' berhasil ditambahkan.")


def show_backlog(user_id, keyword="", media_type="", status=""):
    with connect_db() as db:
        rows = db.execute(
            """
            SELECT media_list.list_id, media_list.status, media_list.priority,
                   media_list.current_progress, media_list.score, media_list.notes,
                   media.media_id, media.title, media.media_type,
                   media.total_progress, media.progress_unit
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.user_id = ?
            ORDER BY media_list.updated_at DESC
            """,
            (user_id,),
        ).fetchall()

    results = []
    for row in rows:
        if keyword != "" and keyword.lower() not in row["title"].lower():
            continue
        if media_type != "" and row["media_type"] != media_type:
            continue
        if status != "" and row["status"] != status:
            continue
        results.append(row)

    if len(results) == 0:
        print("\nBelum ada media yang cocok.")
        return

    print("\n=== Daftar Media ===")
    for row in results:
        if row["total_progress"] is None:
            total_text = "-"
        else:
            total_text = str(row["total_progress"])

        if row["progress_unit"] is None:
            unit = ""
        else:
            unit = row["progress_unit"]

        print(f"\n[{row['list_id']}] {row['title']} ({row['media_type']})")
        print(f"    Status    : {row['status']}")
        print(f"    Prioritas : {row['priority']}")
        print(f"    Progres   : {row['current_progress']}/{total_text} {unit}")

        if row["score"] is not None:
            print(f"    Skor      : {row['score']}")
        if row["notes"] is not None and row["notes"] != "":
            print(f"    Catatan   : {row['notes']}")


def edit_media(user_id):
    print("\n=== Ubah Media ===")
    list_id = ask_number("Masukkan ID media yang ingin diubah: ")
    if list_id is None:
        return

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
            print("Media tidak ditemukan.")
            return

        print("Kosongkan input untuk mempertahankan nilai lama.")
        title = input_with_keep("Judul", item["title"])
        status = choose_option_with_keep("Status", STATUSES, item["status"])
        priority = choose_option_with_keep("Prioritas", PRIORITIES, item["priority"])
        score = ask_score_with_keep("Skor", item["score"])
        notes = input_with_keep("Catatan", item["notes"])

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

    print("Media berhasil diubah.")


def delete_media(user_id):
    print("\n=== Hapus Media ===")
    list_id = ask_number("Masukkan ID media yang ingin dihapus: ")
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
            print("Media tidak ditemukan.")
            return

        confirm = input(f"Hapus '{item['title']}'? (y/n): ").strip().lower()
        if confirm != "y":
            print("Dibatalkan.")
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

    print("Media berhasil dihapus.")


def log_progress(user_id):
    print("\n=== Catat Progres ===")
    list_id = ask_number("Masukkan ID media: ")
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
            print("Media tidak ditemukan.")
            return

        if item["total_progress"] is None:
            total_text = "-"
        else:
            total_text = str(item["total_progress"])

        print(f"Media   : {item['title']}")
        print(f"Progres : {item['current_progress']}/{total_text} {item['progress_unit']}")

        new_progress = ask_number("Progres baru: ")
        if new_progress is None:
            print("Progres tidak diubah.")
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
            print("Progres tersimpan. Media ditandai Selesai.")
        else:
            print("Progres berhasil disimpan.")


def show_dashboard(user_id):
    with connect_db() as db:
        rows = db.execute(
            "SELECT status, COUNT(*) AS total FROM media_list WHERE user_id = ? GROUP BY status",
            (user_id,),
        ).fetchall()

        total_row = db.execute(
            "SELECT COUNT(*) AS total FROM media_list WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    print("\n=== Dashboard ===")
    print(f"Total media: {total_row['total']}")

    for status in STATUSES:
        count = 0
        for row in rows:
            if row["status"] == status:
                count = row["total"]
        print(f"{status}: {count}")


def show_history(user_id):
    with connect_db() as db:
        rows = db.execute(
            """
            SELECT media_list.list_id, media_list.completed_at,
                   media.title, media.media_type
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.user_id = ? AND media_list.status = 'Selesai'
            ORDER BY media_list.completed_at DESC
            """,
            (user_id,),
        ).fetchall()

    if len(rows) == 0:
        print("\nBelum ada media yang selesai.")
        return

    print("\n=== Riwayat Selesai ===")
    for row in rows:
        print(f"[{row['list_id']}] {row['title']} ({row['media_type']}) - selesai {row['completed_at']}")


def search_media(user_id):
    keyword = input("\nKata kunci judul: ").strip()
    show_backlog(user_id, keyword=keyword)


def filter_media(user_id):
    media_type = choose_from_list("Jenis media:", ["Semua"] + MEDIA_TYPES)
    if media_type == "Semua":
        media_type = ""

    status = choose_from_list("Status:", ["Semua"] + STATUSES)
    if status == "Semua":
        status = ""

    show_backlog(user_id, media_type=media_type, status=status)
