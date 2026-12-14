from constants import MEDIA_TYPES, STATUSES, PRIORITIES
from database.connection import connect_db
from genres import get_genre_names
from helpers import choose_from_list, consoleTheme



def show_backlog(
    user_id,
    keyword="",
    media_type="",
    status="",
    priority_order=""
):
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

    # Sorting berdasarkan priorita
    if priority_order in ("asc", "desc"):
        priority_rank = {
            priority: index
            for index, priority in enumerate(PRIORITIES)
        }

        results.sort(
            key=lambda row: (
                row["priority"] not in priority_rank,
                (
                    -priority_rank.get(row["priority"], 0)
                    if priority_order == "desc"
                    else priority_rank.get(row["priority"], len(PRIORITIES))
                )
            )
        )

    if len(results) == 0:
        consoleTheme.print(f"\n[warn]Belum ada media yang cocok.[/warn]")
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

        genre_names = get_genre_names(row["media_id"])
        if len(genre_names) > 0:
            print("    Genre     : " + ", ".join(genre_names))

        print(f"    Progres   : {row['current_progress']}/{total_text} {unit}")

        if row["score"] is not None:
            print(f"    Skor      : {row['score']}")
        if row["notes"] is not None and row["notes"] != "":
            print(f"    Catatan   : {row['notes']}")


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

def sort_media(user_id):
    print("\n=== Urutkan Prioritas ===")
    print("1. Tinggi ke Rendah")
    print("2. Rendah ke Tinggi")

    choice = input("Pilih urutan: ").strip()

    if choice == "1":
        show_backlog(user_id, priority_order="desc")

    elif choice == "2":
        show_backlog(user_id, priority_order="asc")

    else:
        print("Pilihan tidak valid.")

def show_media_favorite(user_id):
    with connect_db() as db:
        hasil_favorite = db.execute(
            """
            SELECT ml.list_id, m.title, m.media_type
            FROM media m
            JOIN media_list ml ON m.media_id = ml.media_id
            WHERE m.is_favorite = 1 AND ml.user_id = ?
            ORDER BY ml.updated_at DESC
            """, (user_id,)
            ).fetchall()
        if len(hasil_favorite) == 0:
            consoleTheme.print(f"\n[warn]Belum ada media favorite.[/warn]")
            return
        print("\n=== Daftar Media Favorite ===")
        for row in hasil_favorite:
            print(f"[{row['list_id']}] {row['title']} ({row['media_type']})")
        
def show_media_detail(user_id):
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
        return

    print("\n=== Pilih Media untuk Lihat Detail ===")
    for row in rows:
        print(f"[{row['list_id']}] {row['title']} ({row['media_type']})")

    list_id = input("Masukkan ID media: ").strip()
    if not list_id.isdigit():
        consoleTheme.print("[err]Nomor media harus berupa angka.[/err]")
        return

    list_id = int(list_id)

    with connect_db() as db:
        detail = db.execute(
            """
            SELECT media_list.list_id, media_list.status, media_list.priority,
                   media_list.current_progress, media_list.score, media_list.notes,
                   media_list.started_at, media_list.completed_at, media_list.updated_at,
                   media.media_id, media.title, media.media_type, media.description,
                   media.release_status, media.release_date, media.total_progress,
                   media.progress_unit, media.is_favorite
            FROM media_list
            JOIN media ON media_list.media_id = media.media_id
            WHERE media_list.list_id = ? AND media_list.user_id = ?
            """,
            (list_id, user_id),
        ).fetchone()

        if detail is None:
            print("\n[warn]Media tidak ditemukan.[/warn]")
            return

        history_rows = db.execute(
            """
            SELECT progress_value, updated_at
            FROM progress_history
            WHERE list_id = ?
            ORDER BY updated_at DESC, progress_id DESC
            """,
            (list_id,),
        ).fetchall()

    total_text = "-" if detail["total_progress"] is None else str(detail["total_progress"])
    unit = "" if detail["progress_unit"] is None else detail["progress_unit"]
    fav_text = "Ya" if detail["is_favorite"] == 1 else "Tidak"
    genre_names = get_genre_names(detail["media_id"])

    print(f"\n=== Detail Media: {detail['title']} ===")
    print(f"Jenis Media    : {detail['media_type']}")
    print(f"Status         : {detail['status']}")
    print(f"Prioritas      : {detail['priority'] or '-'}")
    print(f"Favorite       : {fav_text}")
    print(f"Genre          : {', '.join(genre_names) if genre_names else '-'}")
    print(f"Progres        : {detail['current_progress']}/{total_text} {unit}")
    print(f"Skor Pribadi   : {detail['score'] if detail['score'] is not None else '-'}")
    print(f"Status Rilis   : {detail['release_status'] or '-'}")
    print(f"Tanggal Rilis  : {detail['release_date'] or '-'}")
    print(f"Mulai          : {detail['started_at'] or '-'}")
    print(f"Selesai        : {detail['completed_at'] or '-'}")
    print(f"Terakhir Ubah  : {detail['updated_at'] or '-'}")
    print(f"Deskripsi      : {detail['description'] or '-'}")
    print(f"Catatan        : {detail['notes'] or '-'}")

    print("\n--- Riwayat Progres ---")
    if len(history_rows) == 0:
        print("[warn]Belum ada riwayat perubahan progres.[/warn]")
    else:
        for h in history_rows:
            print(f"- {h['updated_at']} : {h['progress_value']}/{total_text} {unit}")
