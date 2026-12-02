"""Build DuckLake, publish to MotherDuck, and validate data."""

import os
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "warehouse/jawa_timur_v3.duckdb"
LAKE = ROOT / "warehouse/jatim_v3.ducklake"

TABLES = [
    "dim_wilayah",
    "dim_tahun",
    "dim_jenjang",
    "fact_pendidikan",
    "fact_sosial"
]

VIEWS = ["v_pendidikan", "v_wilayah"]


def validate(con, source, target):
    diff = con.execute(f"""
        SELECT COUNT(*) FROM (
            (SELECT * FROM {source}
             EXCEPT ALL SELECT * FROM {target})
            UNION ALL
            (SELECT * FROM {target}
             EXCEPT ALL SELECT * FROM {source})
        )
    """).fetchone()[0]

    if diff != 0:
        raise RuntimeError(f"Validation failed: {target}")

    print(f"{target}: LULUS | Selisih: {diff}")


def publish():
    token = (
        os.getenv("motherduck_token")
        or os.getenv("MOTHERDUCK_TOKEN")
    )

    if not token:
        raise RuntimeError("MotherDuck token unavailable")

    os.environ["motherduck_token"] = token

    with duckdb.connect(str(DB), read_only=True) as local:
        checks = local.execute(
            (ROOT / "sql/validation_v3.sql").read_text()
        ).df()

        if checks.empty or not checks.lulus.all():
            raise RuntimeError("Local validation failed")

        views = local.execute("""
            SELECT view_name, sql
            FROM duckdb_views()
            WHERE schema_name = 'dw'
            AND view_name IN ('v_pendidikan', 'v_wilayah')
        """).fetchall()

    print("\n=== DUCKLAKE ===")

    with duckdb.connect() as src:
        src.execute("INSTALL ducklake")
        src.execute("LOAD ducklake")
        src.execute(f"ATTACH '{DB}' AS lokal (READ_ONLY)")
        src.execute(f"ATTACH 'ducklake:{LAKE}' AS lake_v3")

        for t in TABLES:
            src.execute(f"""
                CREATE OR REPLACE TABLE lake_v3.{t}
                AS SELECT * FROM lokal.dw.{t}
            """)

            validate(src, f"lokal.dw.{t}", f"lake_v3.{t}")

        print("\n=== MOTHERDUCK ===")

        with duckdb.connect("md:") as cloud:
            cloud.execute(
                "CREATE DATABASE IF NOT EXISTS jatim_dw_v3"
            )
            cloud.execute("USE jatim_dw_v3")
            cloud.execute("CREATE SCHEMA IF NOT EXISTS dw")

            for t in TABLES:
                data = src.execute(
                    f"SELECT * FROM lake_v3.{t}"
                ).to_arrow_table()

                cloud.register("upload_data", data)

                cloud.execute(f"""
                    CREATE OR REPLACE TABLE dw.{t}
                    AS SELECT * FROM upload_data
                """)

                validate(cloud, "upload_data", f"dw.{t}")
                cloud.unregister("upload_data")

            print("\n=== ANALYTICAL VIEWS ===")

            for name, sql in views:
                cloud.execute(sql.replace(
                    "CREATE VIEW",
                    "CREATE OR REPLACE VIEW", 1
                ))

                data = src.execute(
                    f"SELECT * FROM lokal.dw.{name}"
                ).to_arrow_table()

                cloud.register("validation_data", data)
                validate(cloud, "validation_data", f"dw.{name}")
                cloud.unregister("validation_data")

    print("\nPUBLICATION SUCCESSFUL")


if __name__ == "__main__":
    publish()
