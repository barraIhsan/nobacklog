import sqlite3

import builtins
import rich
from rich.console import Console
from rich.theme import Theme

console = Console(style="bold purple")
original_print = builtins.print

def custom_print(*args, **kwargs):
    console.print(*args, **kwargs)

builtins.print = custom_print


from auth import login, register, guest_login,show_profile,edit_profile,change_password
from helpers import consoleTheme
from backlog import (
    filter_media,
    search_media,
    show_backlog,
    show_dashboard,
    show_history,
    sort_media,
    show_media_favorite,
    show_media_detail
)
from database.schema import create_tables
from genres import add_genre, show_genres,delete_genre
from media import add_media, delete_media, edit_media, log_progress, append_favorite, hapus_media_dari_favorite


def main_menu(user):
    while True:
        consoleTheme.print(f"\n=== Menu Utama ([success]{user['name']}[/success]) ===")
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
        print("12. Tambah Media ke Favorite")
        print("13. Lihat Media Favorite")
        print("14. Hapus Media dari favorite")
        print("15. Profil")
        print("16. Lihat Detail Media")
        print("17. Logout")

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
            append_favorite(user["user_id"])
        elif choice == "13":
            show_media_favorite(user["user_id"])
        elif choice == "14":
            hapus_media_dari_favorite(user["user_id"])
        elif choice == "15":
            user = profile_menu(user)
        elif choice == "16":
            show_media_detail(user["user_id"])
        elif choice == "17":
            print("Logout berhasil.")
            break
        else:
            print("Pilihan tidak valid.")

def guest_menu():
    while True:
        print("\n=== Menu Utama (Guest) ===")
        print("* Anda sedang memakai Mode Guest (data hanya berlaku selama sesi ini).")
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
        print("12. Tambah Media Ke Favorite")
        print("13. Lihat Media Favorite")
        print("14. Hapus Media dari Favorite")
        print("15. Keluar Mode Guest")

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            print("\n=== Dashboard (Mode Guest) ===")
            print("* Anda sedang memakai Mode Guest.")
            print("Total media: 0")
            print("Ingin Dinikmati: 0")
            print("Sedang Dinikmati: 0")
            print("Ditunda: 0")
            print("Selesai: 0")
        elif choice in ("2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14"):
            print("\n* Fitur ini hanya tersedia untuk pengguna yang sudah Login.")
            print("1. Ke Halaman Login / Registrasi")
            print("2. Kembali ke Dashboard Guest")
            sub_choice = input("Pilih opsi: ").strip()
            if sub_choice == "1":
                break
        elif choice == "15":
            print("Keluar dari Mode Guest.")
            break
        else:
            print("Pilihan tidak valid.")

def genre_menu():
    while True:
        print("\n=== Kelola Genre ===")
        print("1. Lihat Genre")
        print("2. Tambah Genre")
        print("3. Hapus Genre")
        print("4. Kembali")

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            show_genres()
        elif choice == "2":
            add_genre()
        elif choice == "3":
            delete_genre()
        elif choice == "4":
            break
        else:
            print("Pilihan tidak valid.")

def profile_menu(user):
    while True:
        show_profile(user)
        print("\n[1] Ubah Profil")
        print("[2] Ubah Password")
        print("[0] Kembali")

        choice = input("\nPilih menu: ").strip()

        if choice == "1":
            user = edit_profile(user)
        elif choice == "2":
            change_password(user)
        elif choice == "0":
            break
        else:
            print("Pilihan tidak valid.")

    return user


def login_menu():
    while True:
        print("\n=== NoBacklog ===")
        print("1. Registrasi")
        print("2. Login")
        print("3. Masuk sebagai Guest")
        print("4. Keluar")

        choice = input("Pilih menu: ").strip()

        if choice == "1":
            register()
        elif choice == "2":
            user = login()
            if user is not None:
                main_menu(user)
        elif choice == "3":
            guest_login()
            guest_menu()
        elif choice == "4":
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
