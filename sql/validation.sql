SELECT '38 wilayah' AS pemeriksaan, count(*)=38 AS lulus FROM dw.dim_wilayah
UNION ALL SELECT '1 tahun', count(*)=1 FROM dw.dim_tahun
UNION ALL SELECT '3 jenjang', count(*)=3 FROM dw.dim_jenjang
UNION ALL SELECT '114 fakta pendidikan', count(*)=114 FROM dw.fact_pendidikan
UNION ALL SELECT '38 fakta sosial', count(*)=38 FROM dw.fact_sosial
UNION ALL SELECT '38 wilayah view', count(*)=38 FROM dw.v_wilayah
UNION ALL SELECT '29 kabupaten dan 9 kota', count(*) FILTER(WHERE jenis_wilayah='Kabupaten')=29 AND count(*) FILTER(WHERE jenis_wilayah='Kota')=9 FROM dw.dim_wilayah
UNION ALL SELECT 'total sekolah sesuai raw', (SELECT sum(sekolah) FROM dw.fact_pendidikan)=(SELECT sum(sd+smp+sma) FROM raw.jumlah_sekolah)
UNION ALL SELECT 'total guru sesuai raw', (SELECT sum(guru) FROM dw.fact_pendidikan)=(SELECT sum(sd+smp+sma) FROM raw.jumlah_guru)
UNION ALL SELECT 'total murid sesuai raw', (SELECT sum(murid) FROM dw.fact_pendidikan)=(SELECT sum(sd+smp+sma) FROM raw.jumlah_murid)
UNION ALL SELECT 'tidak ada penggandaan IPM', count(*)=count(DISTINCT kabupaten_kota) FROM dw.v_wilayah;
