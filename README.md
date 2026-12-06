# Enterprise Retail & Customer Intelligence Platform

Implementasi proyek EDS berdasarkan brief dosen dan proposal proyek.

## Teknologi
- Python + Pandas untuk ETL
- PostgreSQL sebagai Enterprise Data Warehouse
- Star Schema: `fact_sales` + `dim_customer`, `dim_product`, `dim_store`, `dim_date`
- `fact_reviews` sebagai tabel analitik tambahan untuk menyimpan detail review
- Streamlit + Plotly untuk dashboard
- Pytest untuk automated testing

## 1. Persiapan Windows 11
Pastikan Python 3.10+ dan PostgreSQL sudah terpasang. Buat database kosong bernama `eds_retail` melalui pgAdmin atau SQL Shell.

Buka folder proyek di VS Code, lalu jalankan PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`, isi `DB_PASSWORD` dengan password PostgreSQL lokal.

## 2. Inisialisasi dan ETL

```powershell
python -m run_project all
```

Perintah tersebut membuat tabel, menyiapkan akun demo, lalu menjalankan ETL.

Untuk menjalankan ulang ETL:

```powershell
python -m run_project etl
```

ETL menggunakan full refresh dalam satu transaksi PostgreSQL. Jika gagal, transaksi akan di-rollback. Ini membuat hasil pemuatan dapat diulang secara idempotent untuk dataset sumber yang sama.

## 3. Akun demo dashboard

| Username | Password awal | Role |
|---|---|---|
| admin | AdminDemo!2026 | Admin/Data Engineer |
| analyst | AnalystDemo!2026 | Business Analyst |
| executive | ExecutiveDemo!2026 | Executive |

Ganti password demo sebelum penggunaan di luar demonstrasi lokal. Login aplikasi menggunakan hash PBKDF2. Pembatasan akses dashboard berbasis role aplikasi. Untuk pembatasan tingkat database PostgreSQL, lihat `sql/postgres_roles.sql`, ubah password role sebelum menjalankannya.

## 4. Dashboard

```powershell
python -m streamlit run dashboard/dashboard.py
```

Dashboard menampilkan KPI, tren penjualan, performa kategori/wilayah/produk, customer analytics, sentiment analysis, dan monitoring Data Quality.

Data diperbarui setelah ETL dijalankan dan dashboard di-rerun/refresh. Ini adalah refresh berbasis permintaan, bukan streaming real-time.

## 5. Pengujian

```powershell
python -m pytest -v
```

Unit tests untuk sentiment, Data Quality, dan governance dapat dijalankan tanpa PostgreSQL. Integration tests akan dilewati jika PostgreSQL belum tersedia.

## 6. Data Quality
Pemeriksaan meliputi completeness, uniqueness, validity, accuracy, timeliness, dan consistency referensi master. Laporan ditulis ke `reports/data_quality_report.csv` dan disimpan di tabel `dq_results`.

## 7. Governance
- PII email disamarkan sebelum masuk ke dimensi pelanggan.
- Role aplikasi: admin, analyst, executive.
- Metadata dictionary disimpan pada `data_dictionary`.
- ETL lineage disimpan pada `etl_lineage`.
- Retention script tersedia melalui `python -m src.retention`.

## Batasan yang perlu disampaikan saat presentasi
1. Sentiment analysis saat ini menggunakan lexicon-based baseline berbahasa Indonesia, bukan model machine learning terlatih. Konteks, negasi, sarkasme, dan kata di luar kamus dapat salah diklasifikasikan.
2. Data contoh merupakan dataset demonstrasi, bukan data transaksi perusahaan sungguhan.
3. Dashboard membaca data saat halaman dijalankan ulang; belum menggunakan event streaming atau scheduler real-time.
4. Retention script mengarsipkan fact sales yang lebih tua dari lima tahun ke tabel archive. Jalankan secara terjadwal oleh operator; tidak berjalan otomatis.
5. RBAC aplikasi melindungi tampilan dashboard. Untuk produksi, gunakan akun PostgreSQL terpisah dan secret management yang sesuai.
