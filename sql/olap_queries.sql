-- Slice: one level.
SELECT * FROM dw.v_pendidikan WHERE jenjang='SD' AND tahun=2025 ORDER BY kabupaten_kota;
-- Dice: a defined analytical subset, no arbitrary causal claim.
SELECT * FROM dw.v_wilayah WHERE jenis_wilayah='Kabupaten' AND kemiskinan_pct>=10 ORDER BY ipm;
-- Drill-down: region -> level.
SELECT kabupaten_kota,jenjang,sekolah,guru,murid FROM dw.v_pendidikan WHERE kabupaten_kota='Tulungagung' ORDER BY jenjang;
-- Roll-up: level and total. Ratio of sums, not mean of ratios.
SELECT CASE WHEN GROUPING(jenjang)=1 THEN 'TOTAL' ELSE jenjang END AS jenjang,
 sum(sekolah) AS sekolah,sum(guru) AS guru,sum(murid) AS murid,
 round(sum(murid)::DOUBLE/NULLIF(sum(guru),0),2) AS rasio_murid_guru
FROM dw.v_pendidikan GROUP BY ROLLUP(jenjang) ORDER BY GROUPING(jenjang),jenjang;
-- Cube: region type and level (additive counts only).
SELECT CASE WHEN GROUPING(jenis_wilayah)=1 THEN 'SEMUA' ELSE jenis_wilayah END AS jenis_wilayah,
 CASE WHEN GROUPING(jenjang)=1 THEN 'SEMUA' ELSE jenjang END AS jenjang,
 sum(sekolah) AS sekolah,sum(guru) AS guru,sum(murid) AS murid
FROM dw.v_pendidikan GROUP BY CUBE(jenis_wilayah,jenjang) ORDER BY GROUPING(jenis_wilayah),GROUPING(jenjang),jenis_wilayah,jenjang;
-- Pivot: conditional aggregation, no repeated social facts.
SELECT kabupaten_kota, sum(murid) FILTER(WHERE jenjang='SD') AS sd,
 sum(murid) FILTER(WHERE jenjang='SMP') AS smp, sum(murid) FILTER(WHERE jenjang='SMA') AS sma
FROM dw.v_pendidikan GROUP BY kabupaten_kota ORDER BY kabupaten_kota;
-- Non-additive indicators: explicitly unweighted mean across districts/cities.
SELECT jenis_wilayah,count(*) AS n,avg(ipm) AS rerata_ipm_antarwilayah,avg(kemiskinan_pct) AS rerata_persen_antarwilayah,
 corr(ipm,rls_15plus) AS r_ipm_rls15,corr(ipm,rls_25plus) AS r_ipm_rls25,corr(rls_15plus,kemiskinan_pct) AS r_rls15_kemiskinan
FROM dw.v_wilayah GROUP BY jenis_wilayah;
