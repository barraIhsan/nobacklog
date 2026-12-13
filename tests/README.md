# Panduan Unit Test NoBacklog

Folder ini berisi test otomatis untuk seluruh fitur aplikasi NoBacklog.
Tujuannya supaya kalau ada perubahan kode, kita langsung tahu fitur mana yang rusak.

## Cara menjalankan

Jalankan dari **folder utama project** (folder yang berisi `main.py`):

```bash
python3 -m unittest discover -v
```

Kalau semua lulus, bagian akhirnya akan seperti ini:

```text
OK
```

Jalankan satu file saja:

```bash
python3 -m unittest tests.test_auth -v
```

Jalankan satu test saja:

```bash
python3 -m unittest tests.test_auth.RegisterTests.test_register_saves_new_user -v
```

> Jangan menjalankan `python3 tests/test_auth.py` langsung.
> File test memakai import relatif, jadi harus dijalankan lewat `unittest`.

## Isi folder

| File | Yang diuji |
| --- | --- |
| `support.py` | Alat bantu: database sementara dan simulasi input user |
| `test_auth.py` | Registrasi, login, guest, profil, ubah password |
| `test_genres.py` | Lihat, tambah, pilih, ganti, dan hapus genre |
| `test_media.py` | Tambah, ubah, hapus media, progres, favorite |
| `test_backlog.py` | Daftar media, dashboard, riwayat, cari, filter, urut, detail |
| `test_main.py` | Menu utama, menu guest, menu genre/profil/login |
| `test_database.py` | Pembuatan tabel, cascade, dan koneksi SQLite |
| `test_helpers.py` | Fungsi bantu input di `helpers.py` |

## Istilah yang dipakai

### 1. Test case

Satu method yang namanya diawali `test_` adalah satu skenario.
Kalau method itu selesai tanpa error, artinya skenario **lulus**.

```python
def test_add_genre_rejects_empty_name(self):
    ...
```

### 2. `assert...`

Assert adalah pengecekan. Kalau hasilnya tidak sesuai, test langsung gagal.

```python
self.assertEqual(result, 12)        # hasil harus sama dengan 12
self.assertIn("berhasil", output)   # output harus mengandung kata "berhasil"
self.assertIsNone(result)           # hasil harus None
```

### 3. `DatabaseTestCase`

Semua test yang butuh database mewarisi `DatabaseTestCase` dari `support.py`.

Class ini otomatis:
- membuat database sementara di folder temp,
- membuat semua tabel,
- mengembalikan database asli setelah test selesai.

Jadi **database asli `nobacklog.db` tidak akan berubah**.

### 4. `run_cli(...)`

Fungsi aplikasi memakai `input()` dan `print()`. Saat test, kita tidak mau mengetik manual.

`run_cli` menjalankan fungsi sambil:
- mengisi `input()` dengan daftar teks yang kita tentukan,
- menangkap semua `print()` ke dalam variabel `output`.

```python
result, output = run_cli(add_genre, inputs=["Action"])
```

Artinya: jalankan `add_genre()`, seolah-olah user mengetik `Action`, lalu simpan hasil dan output-nya.

### 5. `mock.patch.object(...)`

Dipakai di `test_main.py` untuk mengganti fungsi asli dengan fungsi palsu (mock).

Contoh: kita ingin memastikan pilihan menu 3 memanggil `add_media`.
Kita tidak perlu benar-benar menambah media; cukup cek apakah `add_media` dipanggil.

```python
with mock.patch.object(app, "add_media") as add_media:
    run_cli(app.main_menu, user, inputs=["3", "17"])

add_media.assert_called_once_with(user["user_id"])
```

### 6. `subTest`

Dipakai kalau beberapa data diuji dengan cara yang sama.
Kalau satu data gagal, data lain tetap dijalankan dan hasilnya dilaporkan terpisah.

## Contoh membaca satu test

```python
def test_add_genre_rejects_empty_name(self):
    # 1. Jalankan add_genre, seolah-olah user langsung menekan Enter.
    _, output = run_cli(add_genre, inputs=[""])

    # 2. Pastikan pesan yang benar muncul.
    self.assertIn("Nama genre wajib diisi.", output)

    # 3. Pastikan tidak ada genre yang benar-benar tersimpan.
    self.assertEqual(self.fetch_one("SELECT COUNT(*) AS total FROM genre")["total"], 0)
```

Cara membacanya:
1. Siapkan input.
2. Jalankan fungsi.
3. Cek output.
4. Cek isi database.

## Cara menambah test baru

1. Pilih file yang sesuai fitur.
2. Buat method baru di class yang sesuai, namanya diawali `test_`.
3. Siapkan data dengan helper kalau perlu:
   - `self.create_user()`
   - `self.create_media(user_id, ...)`
   - `self.create_genre("Action")`
   - `self.add_progress_history(list_id, 40)`
4. Jalankan fungsi dengan `run_cli(...)`.
5. Cek hasilnya dengan `assert`.

Contoh:

```python
def test_add_media_rejects_empty_title(self):
    user_id = self.create_user()

    _, output = run_cli(add_media, user_id, inputs=[""])

    self.assertIn("Judul wajib diisi.", output)
```

## Catatan penting

- Nama method test memakai bahasa Inggris agar sama dengan nama fungsi di kode aplikasi
  (`add_media`, `show_backlog`, dan seterusnya).
- Setiap test harus **berdiri sendiri**. Jangan bergantung pada test lain.
- Setiap test mendapat database baru, jadi urutan test tidak berpengaruh.
- Kalau menambah fitur baru, tambahkan juga test-nya di file yang sesuai.
- Test menu di `test_main.py` butuh Python 3.10+ karena memakai sintaks `with (...)`.
