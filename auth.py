import hashlib

from database.connection import connect_db
from helpers import consoleTheme


def hash_password(password):
    # Password is changed into a hash so it is not saved as plain text.
    return hashlib.sha256(password.encode()).hexdigest()


def register():
    print("\n=== Registrasi ===")
    username = input("Username: ").strip()
    name = input("Nama lengkap: ").strip()
    email = input("Email: ").strip()
    password = input("Password: ").strip()
    confirm_password = input("Konfirmasi password: ").strip()


    if username == "" or name == "" or email == "" or password == "":
        consoleTheme.print("[warn]Semua data wajib diisi.[/warn]")
        return
    if "@" in username:
        consoleTheme.print("[warn]Username tidak boleh mengandung karakter '@'[/warn]")
        return
    if "@" not in email:
        consoleTheme.print("[warn]Format email tidak valid[/warn]")
        return
    if len(password) < 6:
        consoleTheme.print("[warn]Password minimal 6 karakter[/warn]")
        return
    if confirm_password != password:
        consoleTheme.print("[warn]Konfirmasi Password tidak cocok[/warn]")
        return

    with connect_db() as db:
        existing = db.execute(
            "SELECT user_id FROM user WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()

        if existing is not None:
            consoleTheme.print("[warn]Username atau email sudah dipakai.[/warn]")
            return

        db.execute(
            "INSERT INTO user (username, name, email, password_hash) VALUES (?, ?, ?, ?)",
            (username, name, email, hash_password(password)),
        )

    consoleTheme.print("[success]Registrasi berhasil. Silakan login.[/success]")


def login():
    print("\n=== Login ===")
    username = input("Username atau email: ").strip()
    password = input("Password: ").strip()

    with connect_db() as db:
        user = db.execute(
            "SELECT * FROM user WHERE username = ? OR email = ?",
            (username, username),
        ).fetchone()

    if user is None:
        consoleTheme.print("[warn]Akun tidak ditemukan.[/warn]")
        return None

    if user["password_hash"] != hash_password(password):
        consoleTheme.print("[err]Password salah.[/err]")
        return None

    consoleTheme.print(f"\n[success]Selamat datang, {user['name']}![/success]")
    return user

def guest_login():
    consoleTheme.print("\n* [warn]Anda sedang memakai Mode Guest (data tidak tersimpan permanen).[/warn]")
    return {"user_id": None, "name": "Guest", "role": "guest"}

def show_profile(user):
    with connect_db() as db:
        current = db.execute(
            "SELECT user_id, username, name, email FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

    if current is None:
        print("[warn]Data profil tidak ditemukan.[/warn]")
        return

    consoleTheme.print("\n[warn]=== Profil Pengguna ===[/warn]")
    left_top = f"Name     : {current['name']}"
    left_bottom = f"Username : {current['username']}"
    print(f"{left_top:<38} Email    : {current['email']}")
    print(f"{left_bottom:<38} Password : ********")

def edit_profile(user):
    with connect_db() as db:
        current = db.execute(
            "SELECT user_id, username, name, email FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

    if current is None:
        consoleTheme.print("[warn]Data profil tidak ditemukan.[/warn]")
        return user

    consoleTheme.print("\n[warn]=== Ubah Profil ===[/warn]")
    consoleTheme.print("[warn](Kosongkan dan tekan Enter jika tidak ingin mengubah)[/warn]")
    new_name = input(f"Nama lengkap [{current['name']}]: ").strip()
    new_email = input(f"Email [{current['email']}]: ").strip()

    if new_name == "":
        new_name = current["name"]
    if new_email == "":
        new_email = current["email"]

    if "@" not in new_email:
        consoleTheme.print("[err]Format email tidak valid.[/err]")
        return user

    with connect_db() as db:
        existing = db.execute(
            "SELECT user_id FROM user WHERE email = ? AND user_id != ?",
            (new_email, user["user_id"]),
        ).fetchone()

        if existing is not None:
            consoleTheme.print("[warn]Email sudah digunakan oleh akun lain.[/warn]")
            return user

        db.execute(
            "UPDATE user SET name = ?, email = ? WHERE user_id = ?",
            (new_name, new_email, user["user_id"]),
        )
        updated = db.execute(
            "SELECT * FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

    consoleTheme.print("[success]Profil berhasil diperbarui.[/success]")
    return updated

def change_password(user):
    consoleTheme.print("\n[warn]=== Ubah Password ===[/warn]")
    old_password = input("Password lama: ").strip()
    new_password = input("Password baru: ").strip()
    confirm_password = input("Konfirmasi password baru: ").strip()

    if old_password == "" or new_password == "" or confirm_password == "":
        consoleTheme.print("[warn]Semua data wajib diisi.[/warn]")
        return

    with connect_db() as db:
        current = db.execute(
            "SELECT password_hash FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

        if current is None:
            consoleTheme.print("[warn]Akun tidak ditemukan.[/warn]")
            return

        if current["password_hash"] != hash_password(old_password):
            consoleTheme.print("[err]Password lama salah.[/err]")
            return

        if len(new_password) < 6:
            consoleTheme.print("[warn]Password baru minimal 6 karakter.[/warn]")
            return

        if new_password != confirm_password:
            consoleTheme.print("[warn]Konfirmasi password baru tidak cocok.[/warn]")
            return

        db.execute(
            "UPDATE user SET password_hash = ? WHERE user_id = ?",
            (hash_password(new_password), user["user_id"]),
        )

    consoleTheme.print("[success]Password berhasil diubah.[/success]")
