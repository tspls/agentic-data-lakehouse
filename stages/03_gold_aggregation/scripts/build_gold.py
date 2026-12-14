import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))
from _config.s3_helper import get_s3_connection

MODELS_DIR = Path("stages/03_gold_aggregation/models")
OUTPUT_DIR = Path("stages/03_gold_aggregation/output")
METABASE_SQL_PATH = Path("bi-connectors/metabase_init.sql")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def build_gold():
    con = get_s3_connection()
    sql_files = sorted(MODELS_DIR.glob("*.sql"))

    if not sql_files:
        raise RuntimeError(f"Inga .sql-modeller hittades i {MODELS_DIR}")

    manifest = [
        "# Gold Layer Manifest (Declarative SQL Models)",
        f"- **Antal körda modeller:** {len(sql_files)}",
        "\n## Genererade Gold-tabeller i MinIO S3"
    ]

    metabase_sql_lines = [
        "-- Autogenererad av build_gold.py. Klistra in i Metabase Init SQL.",
        "INSTALL httpfs;",
        "LOAD httpfs;",
        "CREATE SECRET minio_s3 (",
        "    TYPE S3,",
        "    KEY_ID 'admin',",
        "    SECRET 'password123',",
        "    REGION 'us-east-1',",
        "    ENDPOINT 'minio:9000',",
        "    URL_STYLE 'path',",
        "    USE_SSL false",
        ");\n"
    ]

    for sql_file in sql_files:
        table_name = sql_file.stem
        s3_gold_uri = f"s3://gold/{table_name}.parquet"
        query = sql_file.read_text(encoding="utf-8").strip().rstrip(";")

        con.execute(f"COPY ({query}) TO '{s3_gold_uri}' (FORMAT PARQUET);")
        rows = con.execute(f"SELECT * FROM '{s3_gold_uri}'").fetchall()
        cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{s3_gold_uri}'").fetchall()]

        manifest.append(f"\n### `{s3_gold_uri}` ({len(rows)} rader)")
        manifest.append(f"- **Källa:** `{sql_file.as_posix()}`")
        manifest.append(f"- **Kolumner:** `{', '.join(cols)}`")
        for r in rows[:10]:
            manifest.append(f"  - `{r}`")

        metabase_sql_lines.append(
            f"CREATE OR REPLACE VIEW {table_name} AS SELECT * FROM '{s3_gold_uri}';"
        )

    (OUTPUT_DIR / "_manifest.md").write_text("\n".join(manifest), encoding="utf-8")
    METABASE_SQL_PATH.write_text("\n".join(metabase_sql_lines) + "\n", encoding="utf-8")
    print(f"Klart! {len(sql_files)} Gold-modeller byggda och {METABASE_SQL_PATH} uppdaterad.")

if __name__ == "__main__":
    build_gold()
