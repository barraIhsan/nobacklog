"""Unit test untuk aplikasi CLI NoBacklog."""

import warnings

# Aplikasi memakai `with connect_db() as db`. Di sqlite3, blok `with`
# melakukan commit/rollback, tetapi tidak menutup koneksi. Saat test membuat
# banyak koneksi, Python menampilkan ResourceWarning. Warning ini tidak
# memengaruhi hasil test, jadi disembunyikan agar output mudah dibaca.
warnings.filterwarnings("ignore", category=ResourceWarning)
