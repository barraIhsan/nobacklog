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

    if username == "" or name == "" or email == "" or password == "":
        print("Semua data wajib diisi.")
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
