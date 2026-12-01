-- Two fact tables at different grains; never sum IPM/RLS/poverty across levels.
CREATE TABLE dw.dim_wilayah (
 wilayah_id INTEGER PRIMARY KEY, kabupaten_kota VARCHAR UNIQUE NOT NULL,
 jenis_wilayah VARCHAR NOT NULL CHECK (jenis_wilayah IN ('Kabupaten','Kota'))
);
INSERT INTO dw.dim_wilayah SELECT CAST(row_number() OVER (ORDER BY kabupaten_kota) AS INTEGER),
 kabupaten_kota, CASE WHEN kabupaten_kota LIKE 'Kota %' THEN 'Kota' ELSE 'Kabupaten' END FROM raw.ipm;
CREATE TABLE dw.dim_tahun (tahun INTEGER PRIMARY KEY CHECK(tahun BETWEEN 1900 AND 2100));
INSERT INTO dw.dim_tahun SELECT DISTINCT tahun FROM raw.ipm;
CREATE TABLE dw.dim_jenjang (jenjang_id INTEGER PRIMARY KEY, jenjang VARCHAR UNIQUE NOT NULL);
INSERT INTO dw.dim_jenjang VALUES (1,'SD'),(2,'SMP'),(3,'SMA');
CREATE TABLE dw.fact_pendidikan (
 wilayah_id INTEGER REFERENCES dw.dim_wilayah(wilayah_id), tahun INTEGER REFERENCES dw.dim_tahun(tahun),
 jenjang_id INTEGER REFERENCES dw.dim_jenjang(jenjang_id),
 sekolah BIGINT NOT NULL CHECK(sekolah>=0), guru BIGINT NOT NULL CHECK(guru>=0), murid BIGINT NOT NULL CHECK(murid>=0),
 PRIMARY KEY(wilayah_id,tahun,jenjang_id)
);
INSERT INTO dw.fact_pendidikan
SELECT w.wilayah_id,s.tahun,j.jenjang_id,
 CASE j.jenjang WHEN 'SD' THEN s.sd WHEN 'SMP' THEN s.smp ELSE s.sma END,
 CASE j.jenjang WHEN 'SD' THEN g.sd WHEN 'SMP' THEN g.smp ELSE g.sma END,
 CASE j.jenjang WHEN 'SD' THEN m.sd WHEN 'SMP' THEN m.smp ELSE m.sma END
FROM raw.jumlah_sekolah s JOIN raw.jumlah_guru g USING(kabupaten_kota,tahun)
JOIN raw.jumlah_murid m USING(kabupaten_kota,tahun) JOIN dw.dim_wilayah w USING(kabupaten_kota)
CROSS JOIN dw.dim_jenjang j;
CREATE TABLE dw.fact_sosial (
 wilayah_id INTEGER REFERENCES dw.dim_wilayah(wilayah_id), tahun INTEGER REFERENCES dw.dim_tahun(tahun),
 ipm DOUBLE NOT NULL CHECK(ipm BETWEEN 0 AND 100),
 rls_15plus DOUBLE NOT NULL CHECK(rls_15plus BETWEEN 0 AND 30),
 rls_25plus DOUBLE NOT NULL CHECK(rls_25plus BETWEEN 0 AND 30),
 kemiskinan_pct DOUBLE NOT NULL CHECK(kemiskinan_pct BETWEEN 0 AND 100),
 hls DOUBLE NOT NULL CHECK(hls BETWEEN 0 AND 30),
 penduduk_miskin_ribu DOUBLE NOT NULL CHECK(penduduk_miskin_ribu >= 0),
 garis_kemiskinan BIGINT NOT NULL CHECK(garis_kemiskinan > 0),
 PRIMARY KEY(wilayah_id,tahun)
);
INSERT INTO dw.fact_sosial SELECT w.wilayah_id,i.tahun,i.ipm,r.rls_15plus,r25.rls_25plus,k.kemiskinan_pct,
 h.hls,pm.penduduk_miskin_ribu,gk.garis_kemiskinan
FROM raw.ipm i JOIN raw.rls_15plus r USING(kabupaten_kota,tahun)
JOIN raw.rls_25plus r25 USING(kabupaten_kota,tahun)
JOIN raw.kemiskinan_maret k USING(kabupaten_kota,tahun)
JOIN raw.hls h USING(kabupaten_kota,tahun)
JOIN raw.penduduk_miskin pm USING(kabupaten_kota,tahun)
JOIN raw.garis_kemiskinan gk USING(kabupaten_kota,tahun)
JOIN dw.dim_wilayah w USING(kabupaten_kota);
CREATE VIEW dw.v_pendidikan AS SELECT w.kabupaten_kota,w.jenis_wilayah,f.tahun,j.jenjang,f.sekolah,f.guru,f.murid,
 f.murid::DOUBLE/NULLIF(f.guru,0) AS rasio_murid_guru
FROM dw.fact_pendidikan f JOIN dw.dim_wilayah w USING(wilayah_id) JOIN dw.dim_jenjang j USING(jenjang_id);
CREATE VIEW dw.v_wilayah AS
WITH p AS (SELECT wilayah_id,tahun,SUM(sekolah) AS total_sekolah,SUM(guru) AS total_guru,SUM(murid) AS total_murid
 FROM dw.fact_pendidikan GROUP BY wilayah_id,tahun)
SELECT w.kabupaten_kota,w.jenis_wilayah,s.tahun,s.ipm,s.rls_15plus,s.rls_25plus,s.kemiskinan_pct,
 s.hls,s.penduduk_miskin_ribu,s.garis_kemiskinan,
 p.total_sekolah,p.total_guru,p.total_murid,p.total_murid::DOUBLE/NULLIF(p.total_guru,0) AS rasio_murid_guru
FROM dw.fact_sosial s JOIN dw.dim_wilayah w USING(wilayah_id) JOIN p USING(wilayah_id,tahun);
