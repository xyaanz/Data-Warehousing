
import duckdb

def olap_data(p, indikator):

    if indikator not in ["sekolah", "guru", "murid"]:
        raise ValueError("Indikator tidak valid")

    with duckdb.connect() as con:
        con.register("p", p)

        roll = con.sql(f"""
            SELECT COALESCE(jenjang, 'TOTAL') AS jenjang,
                   SUM({indikator}) AS nilai
            FROM p
            GROUP BY ROLLUP(jenjang)
        """).df()

        cube = con.sql(f"""
            SELECT
                COALESCE(jenis_wilayah, 'TOTAL') AS jenis_wilayah,
                COALESCE(jenjang, 'TOTAL') AS jenjang,
                SUM({indikator}) AS nilai
            FROM p
            GROUP BY CUBE(jenis_wilayah, jenjang)
        """).df()

    pivot = p.pivot(
        index="kabupaten_kota",
        columns="jenjang",
        values=indikator
    )

    pivot = pivot.reindex(columns=[
        j for j in ["SD", "SMP", "SMA"]
        if j in pivot.columns
    ])

    return roll, cube, pivot
