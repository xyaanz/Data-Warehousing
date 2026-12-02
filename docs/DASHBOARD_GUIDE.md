# Panduan Dashboard Jawa Timur V3

## Menjalankan dashboard

Dari direktori utama repository:

    pip install -r dashboarddd/requirements.txt
    streamlit run dashboarddd/app_final.py

## Sumber data

- DuckDB lokal V3: tanpa token.
- MotherDuck V3: membutuhkan kredensial yang valid.

## Menu dashboard

### Ringkasan
KPI pendidikan dan peta persebaran wilayah.

### Pendidikan
Perbandingan sekolah, guru, murid, dan rasio murid per guru.

### Sosial dan Kemiskinan
IPM, RLS, HLS, persentase kemiskinan,
jumlah penduduk miskin dan garis kemiskinan.

### OLAP
Slice, Dice, Roll-up, Cube, Drill-down dan Pivot.
Mendukung indikator sekolah, guru dan murid.
Hasil analisis dapat diunduh dalam format CSV.

## Pengujian

    python tests/test_dashboard.py

Hasil pengujian di Colab:

- Filter dan ranking: 6/6 lulus.
- Agregasi OLAP: 9/9 lulus.
- Interaksi dashboard: 23/23 lulus.

## Deployment Streamlit Community Cloud

Repository: xyaanz/Data-Warehousing
Branch: main
Entrypoint: dashboarddd/app_final.py

Gunakan DuckDB lokal untuk akses tanpa token.

## Keterbatasan

- Data menggunakan satu tahun referensi.
- Kemiskinan menggunakan periode Maret 2025.
- Verifikasi sumber primer HLS dan periode pendidikan belum lengkap.
- Pengujian versi final menggunakan DuckDB lokal.
- Deployment publik belum diverifikasi.
- Dashboard dikembangkan dari kode awal kelompok.
