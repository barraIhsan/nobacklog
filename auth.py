import hashlib

from database.connection import connect_db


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
        print("Semua data wajib diisi.")
        return
    if "@" in username:
        print("Username tidak boleh mengandung karakter '@'")
        return
    if "@" not in email:
        print("Format email tidak valid")
        return
    if len(password) < 6:
        print("Password minimal 6 karakter")
        return
    if confirm_password != password:
        print("Konfirmasi Password tidak cocok")
        return

    with connect_db() as db:
        existing = db.execute(
            "SELECT user_id FROM user WHERE username = ? OR email = ?",
            (username, email),
        ).fetchone()

        if existing is not None:
            print("Username atau email sudah dipakai.")
            return

        db.execute(
            "INSERT INTO user (username, name, email, password_hash) VALUES (?, ?, ?, ?)",
            (username, name, email, hash_password(password)),
        )

    print("Registrasi berhasil. Silakan login.")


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
        print("Akun tidak ditemukan.")
        return None

    if user["password_hash"] != hash_password(password):
        print("Password salah.")
        return None

    print(f"\nSelamat datang, {user['name']}!")
    return user

def guest_login():
    print("\n* Anda sedang memakai Mode Guest (data tidak tersimpan permanen).")
    return {"user_id": None, "name": "Guest", "role": "guest"}

def show_profile(user):
    with connect_db() as db:
        current = db.execute(
            "SELECT user_id, username, name, email FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

    if current is None:
        print("Data profil tidak ditemukan.")
        return

    print("\n=== Profil Pengguna ===")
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
        print("Data profil tidak ditemukan.")
        return user

    print("\n=== Ubah Profil ===")
    print("(Kosongkan dan tekan Enter jika tidak ingin mengubah)")
    new_name = input(f"Nama lengkap [{current['name']}]: ").strip()
    new_email = input(f"Email [{current['email']}]: ").strip()

    if new_name == "":
        new_name = current["name"]
    if new_email == "":
        new_email = current["email"]

    if "@" not in new_email:
        print("Format email tidak valid.")
        return user

    with connect_db() as db:
        existing = db.execute(
            "SELECT user_id FROM user WHERE email = ? AND user_id != ?",
            (new_email, user["user_id"]),
        ).fetchone()

        if existing is not None:
            print("Email sudah digunakan oleh akun lain.")
            return user

        db.execute(
            "UPDATE user SET name = ?, email = ? WHERE user_id = ?",
            (new_name, new_email, user["user_id"]),
        )
        updated = db.execute(
            "SELECT * FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

    print("Profil berhasil diperbarui.")
    return updated

def change_password(user):
    print("\n=== Ubah Password ===")
    old_password = input("Password lama: ").strip()
    new_password = input("Password baru: ").strip()
    confirm_password = input("Konfirmasi password baru: ").strip()

    if old_password == "" or new_password == "" or confirm_password == "":
        print("Semua data wajib diisi.")
        return

    with connect_db() as db:
        current = db.execute(
            "SELECT password_hash FROM user WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()

        if current is None:
            print("Akun tidak ditemukan.")
            return

        if current["password_hash"] != hash_password(old_password):
            print("Password lama salah.")
            return

        if len(new_password) < 6:
            print("Password baru minimal 6 karakter.")
            return

        if new_password != confirm_password:
            print("Konfirmasi password baru tidak cocok.")
            return

        db.execute(
            "UPDATE user SET password_hash = ? WHERE user_id = ?",
            (hash_password(new_password), user["user_id"]),
        )

    print("Password berhasil diubah.")
