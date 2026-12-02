# Audit Sumber Data V3

## Cakupan
38 kabupaten/kota dengan 10 indikator.
Tahun referensi warehouse: 2025.

## Status sumber

| Dataset | Status |
|---|---|
| Sekolah, guru, murid | Periode asli belum terkonfirmasi |
| IPM | Dataset awal kelompok |
| RLS 15+ | Dataset awal kelompok |
| RLS 25+ | Data BPS |
| HLS | Verifikasi primer belum lengkap |
| Persentase penduduk miskin | BPS Maret 2025 |
| Jumlah penduduk miskin | BPS Maret 2025 |
| Garis kemiskinan | BPS Maret 2025 |

## Validasi teknis

- Warehouse: 18/18 lulus.
- OLAP: 7/7 lulus.
- Notebook V3: seluruh code cell lulus.
- DuckLake dan MotherDuck: 12/12 pemeriksaan
  termasuk analytical views sebelum restore.

## Keterbatasan

Validasi teknis membuktikan konsistensi internal,
bukan kebenaran seluruh angka terhadap sumber primer.

Sumber rujukan: https://jatim.bps.go.id/
