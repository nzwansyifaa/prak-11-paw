# Praktikum 11 PAW: Kerangka Kerja FastAPI

Hands-on Pertemuan 11 IF25-22014 Pengembangan Aplikasi Web, dikerjakan dari starter code `informatika-itera/IF25-22014-Pengembangan-Aplikasi-Web`.

- NIM: 124140169
- Nilai A: 9, dari digit terakhir NIM
- Nilai B: 6, dari digit kedua dari belakang NIM
- Batas bawaan `GET /matkul`: `5 + A = 14`

## Jawaban

### Tingkat 1

- Soal 1.1: `GET /matkul` menerima query `sks` opsional untuk menyaring data dan query `batas` dengan nilai bawaan 14. Alasannya, query parameter cocok untuk penyaring dan pembatas daftar tanpa mengubah alamat sumber daya.
- Soal 1.2: `GET /matkul/{kode}` mengembalikan detail mata kuliah, atau 404 dengan pesan bila kode tidak ditemukan. Alasannya, kode pada path mengidentifikasi satu sumber daya tertentu.
- Query `sks=tiga` membalas 422 dengan `loc` `["query", "sks"]` dan `msg` "Input should be a valid integer, unable to parse string as an integer".
- `GET /halo/{nama}` membalas pesan sapaan, misalnya `GET /halo/Nazwa` menghasilkan `{"pesan": "Halo, Nazwa!"}`.

### Tingkat 2

- Soal 2.1: Model `MatkulIn` dan `MatkulOut` mewajibkan pola kode `IF00-00000`, nama minimal 3 huruf, dan SKS 1 sampai 6. `POST /matkul` mengembalikan 201 untuk data baru dan 409 bila kode sudah ada. Alasannya, Pydantic memvalidasi body sebelum data masuk ke penyimpanan dan response model menjaga bentuk data yang keluar.
- Soal 2.2: `PUT /matkul/{kode}` mengubah data yang ada dan `DELETE /matkul/{kode}` menghapusnya dengan status 204. SKS 9 ditolak FastAPI dengan status 422 karena melewati batas maksimum 6.

### Tingkat 3

- Soal 3.1: `CORSMiddleware` mengizinkan asal `http://localhost:3000`. Halaman Next.js di `frontend/` mengambil data dari `http://localhost:8000/matkul` dan formulirnya mengirim `POST` ke alamat yang sama. Alasannya, browser memerlukan izin CORS karena frontend dan API berjalan pada port yang berbeda.
- Soal 3.2: Bila API membalas 422, halaman menampilkan `detail[0].msg` di dekat formulir. Bila API membalas 201, halaman menampilkan pesan berhasil dan memuat ulang daftar mata kuliah.

### Pengayaan

Endpoint dipindahkan ke `routers/matkul.py` dengan `APIRouter(prefix="/matkul", tags=["Mata kuliah"])`. Dependency `wajib_kunci` mewajibkan header `X-Kunci: rahasia-124140169` untuk `POST`, `PUT`, dan `DELETE`, lalu membalas 401 bila header salah atau tidak ada.

## Menjalankan API

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev main.py
```

Dokumentasi interaktif tersedia di `http://localhost:8000/docs`.

Contoh tambah data:

```bash
curl -X POST http://localhost:8000/matkul \
  -H "Content-Type: application/json" \
  -H "X-Kunci: rahasia-124140169" \
  -d '{"kode":"IF25-22020","nama":"Sistem Operasi","sks":3}'
```

## Menjalankan frontend

Jalankan API terlebih dahulu, lalu pada terminal lain:

```bash
cd frontend
npm install
npm run dev
```

Buka `http://localhost:3000`.

## Pengujian

```bash
pip install -r requirements-dev.txt
python3 -m pytest -q
cd frontend && npm run build
```

Data masih disimpan di list Python sesuai starter P11, jadi data tambahan hilang saat server dimatikan.
