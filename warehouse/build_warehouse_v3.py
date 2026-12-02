from pathlib import Path
import pandas as pd
import duckdb
from build_warehouse import extract, check

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw_data"

data = extract()

tambahan = {
    "hls": ("hls_2025.csv", "hls"),
    "penduduk_miskin": (
        "penduduk_miskin_maret_2025.csv",
        "penduduk_miskin_ribu"
    ),
    "garis_kemiskinan": (
        "garis_kemiskinan_maret_2025.csv",
        "garis_kemiskinan"
    )
}

ref = set(data["ipm"].kabupaten_kota)

for nama, (file, kolom) in tambahan.items():
    df = pd.read_csv(RAW / file)
    check(df, [kolom], nama)
    assert set(df.kabupaten_kota) == ref
    data[nama] = df

db = ROOT / "warehouse/jawa_timur_v3.duckdb"

with duckdb.connect(str(db)) as con:
    con.execute("BEGIN TRANSACTION")

    con.execute("DROP SCHEMA IF EXISTS dw CASCADE")
    con.execute("DROP SCHEMA IF EXISTS raw CASCADE")
    con.execute("CREATE SCHEMA raw")
    con.execute("CREATE SCHEMA dw")

    for nama, df in data.items():
        con.register("incoming", df)

        con.execute(f"""
            CREATE TABLE raw.{nama}
            AS SELECT * FROM incoming
        """)

        con.unregister("incoming")
        print(f"{nama}: {len(df)} baris")

    con.execute(
        (ROOT / "sql/schema_v3.sql").read_text()
    )

    hasil = con.execute(
        (ROOT / "sql/validation_v3.sql").read_text()
    ).df()

    print("\n=== VALIDASI WAREHOUSE V3 ===")
    print(hasil.to_string(index=False))

    assert hasil.lulus.all()

    print("\n=== FACT SOSIAL V3 ===")
    print(con.sql("DESCRIBE dw.fact_sosial").df())

    con.execute("COMMIT")
    con.execute("CHECKPOINT")

print("\nWAREHOUSE V3 BERHASIL DIBANGUN")
