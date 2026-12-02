
import os
import duckdb

def load_data(source, root, token=None):

    if source == "MotherDuck V3":
        if not token:
            raise RuntimeError("Token MotherDuck belum tersedia.")

        os.environ["motherduck_token"] = token
        con = duckdb.connect("md:jatim_dw_v3")

    elif source == "DuckDB lokal V3":
        db = root / "warehouse/jawa_timur_v3.duckdb"

        if not db.is_file():
            raise FileNotFoundError("Database V3 tidak ditemukan.")

        con = duckdb.connect(str(db), read_only=True)

    else:
        raise ValueError("Sumber data tidak dikenal.")

    try:
        w = con.sql("SELECT * FROM dw.v_wilayah").df()
        p = con.sql("SELECT * FROM dw.v_pendidikan").df()
    finally:
        con.close()

    validate_data(w, p)

    return w, p


def validate_data(w, p):

    if len(w) != 38 or len(p) != 114:
        raise ValueError("Jumlah baris Warehouse V3 tidak sesuai.")

    if w.duplicated(["kabupaten_kota", "tahun"]).any():
        raise ValueError("Duplikasi data wilayah.")

    if p.duplicated(
        ["kabupaten_kota", "tahun", "jenjang"]
    ).any():
        raise ValueError("Duplikasi data pendidikan.")

    if set(w.kabupaten_kota) != set(p.kabupaten_kota):
        raise ValueError("Cakupan wilayah tidak konsisten.")

    if set(p.jenjang) != {"SD", "SMP", "SMA"}:
        raise ValueError("Jenjang pendidikan tidak lengkap.")

    if w.isna().any().any() or p.isna().any().any():
        raise ValueError("Terdapat missing value.")
