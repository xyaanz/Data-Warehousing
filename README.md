# Data Warehouse Jawa Timur 2025

Proyek UAS Data Mining A
Program Studi Sains Data, UPN Veteran Jawa Timur.

## Deskripsi

Integrasi data pendidikan dan sosial-ekonomi
38 kabupaten/kota menggunakan DuckDB, DuckLake,
MotherDuck, SQL OLAP, dan Streamlit.

## Perbandingan Pengembangan

| Aspek | Awal | V3 |
|---|---|---|
| Indikator | 5 | 10 |
| File sumber | 3 | 8 |
| Tabel dimensi | 2 | 3 |
| Tabel fakta | 1 | 2 |
| Schema | Star Schema | Fact Constellation |
| ETL | Notebook | Script otomatis |

## Dataset

1. Jumlah sekolah
2. Jumlah guru
3. Jumlah murid
4. Indeks Pembangunan Manusia
5. Rata-rata Lama Sekolah usia 15+
6. Rata-rata Lama Sekolah usia 25+
7. Harapan Lama Sekolah
8. Persentase penduduk miskin
9. Jumlah penduduk miskin
10. Garis kemiskinan

## Dimensional Modeling

| Tabel | Jumlah baris |
|---|---:|
| dim_wilayah | 38 |
| dim_tahun | 1 |
| dim_jenjang | 3 |
| fact_pendidikan | 114 |
| fact_sosial | 38 |

Grain pendidikan: wilayah, tahun, dan jenjang.
Grain sosial: wilayah dan tahun.

## Instalasi

    git clone https://github.com/xyaanz/Data-Warehousing.git
    cd Data-Warehousing
    pip install duckdb pandas openpyxl pyarrow

## Menjalankan ETL

    python warehouse/build_warehouse_v3.py

## Notebook

Buka DataWarehouse_DatminA.ipynb melalui Google
Colab atau Jupyter Notebook dan jalankan seluruh cell.

## OLAP

- Slice
- Dice
- Drill-down
- Roll-up
- Cube
- Pivot
- Correlation Analysis

## Integrasi Cloud

    python warehouse/publish_cloud_v3.py

Siapkan environment variable motherduck_token
sebelum menjalankan publikasi cloud.

Publikasi bersifat opsional dan mengganti tabel
tujuan pada database jatim_dw_v3.

Jangan menyimpan token dalam source code.

## Hasil Pengujian

| Pengujian | Hasil |
|---|---|
| Integritas warehouse | 18/18 lulus |
| DuckLake | 5/5 lulus |
| MotherDuck | 5/5 lulus |
| Analytical views | 2/2 lulus |
| SQL OLAP | 7/7 lulus |
| Notebook V3 | Lulus |

Pengujian cloud dilakukan sebelum restore runtime.
Warehouse, OLAP, dan notebook telah diuji ulang.

## Ringkasan Hasil

- Sekolah: 25.521
- Guru: 294.886
- Murid: 4.282.023
- Rasio murid per guru: 14,52

## Dashboard

Dashboard V3 memiliki empat menu utama:
Ringkasan, Pendidikan, Sosial dan Kemiskinan, serta OLAP.

    pip install -r dashboarddd/requirements.txt
    streamlit run dashboarddd/app_final.py

Pengujian interaksi dashboard: 23/23 lulus.

Panduan lengkap: [Dashboard Guide](docs/DASHBOARD_GUIDE.md).


## Keterbatasan

- Analisis menggunakan satu tahun referensi.
- Kemiskinan menggunakan periode Maret 2025.
- Verifikasi primer HLS belum sepenuhnya selesai.
- Periode asli dataset pendidikan belum terkonfirmasi.
- Benchmarking performa belum dilakukan.
- Validasi internal tidak menjamin validitas sumber.
- Korelasi tidak membuktikan sebab-akibat.

## Referensi

- BPS Jawa Timur: https://jatim.bps.go.id/
- DuckDB: https://duckdb.org/docs/
- DuckLake: https://ducklake.select/
- MotherDuck: https://motherduck.com/docs/
- Streamlit: https://docs.streamlit.io/
