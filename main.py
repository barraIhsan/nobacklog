import sqlite3

from auth import login, register
from backlog import (
    filter_media,
    search_media,
    show_backlog,
    show_dashboard,
    show_history,
    sort_media,
)
from database.schema import create_tables
from genres import add_genre, show_genres
from media import add_media, delete_media, edit_media, log_progress


def main_menu(user):
    while True:
        print(f"\n=== Menu Utama ({user['name']}) ===")
        print("1. Dashboard")
        print("2. Lihat Semua Media")
        print("3. Tambah Media")
        print("4. Ubah Media")
        print("5. Hapus Media")
        print("6. Catat Progres")
        print("7. Cari Media")
        print("8. Filter Media")
        print("9. Urutkan Prioritas")
        print("10. Riwayat Selesai")
        print("11. Kelola Genre")
        print("12. Logout")

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            show_dashboard(user["user_id"])
        elif choice == "2":
            show_backlog(user["user_id"])
        elif choice == "3":
            add_media(user["user_id"])
        elif choice == "4":
            edit_media(user["user_id"])
        elif choice == "5":
            delete_media(user["user_id"])
        elif choice == "6":
            log_progress(user["user_id"])
        elif choice == "7":
            search_media(user["user_id"])
        elif choice == "8":
            filter_media(user["user_id"])
        elif choice == "9":
            sort_media(user["user_id"])
        elif choice == "10":
            show_history(user["user_id"])
        elif choice == "11":
            genre_menu()
        elif choice == "12":
            print("Logout berhasil.")
            break
        else:
            print("Pilihan tidak valid.")


def genre_menu():
    while True:
        print("\n=== Kelola Genre ===")
        print("1. Lihat Genre")
        print("2. Tambah Genre")
        print("3. Kembali")

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            show_genres()
        elif choice == "2":
            add_genre()
        elif choice == "3":
            break
        else:
            print("Pilihan tidak valid.")


def login_menu():
    while True:
        print("\n=== NoBacklog ===")
        print("1. Registrasi")
        print("2. Login")
        print("3. Keluar")

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            register()
        elif choice == "2":
            user = login()
            if user is not None:
                main_menu(user)
        elif choice == "3":
            print("Terima kasih!")
            break
        else:
            print("Pilihan tidak valid.")


def main():
    try:
        create_tables()
    except sqlite3.Error as error:
        print(f"Database error: {error}")
        return

    login_menu()


if __name__ == "__main__":
    main()
