import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3]))
from _config.s3_helper import get_s3_connection

OUTPUT_DIR = Path("stages/02_silver_cleaning/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def build_silver():
    con = get_s3_connection()
    s3_silver_uri = "s3://silver/transactions.parquet"
    parsed_json = OUTPUT_DIR / "_parsed_unstructured.json"
    queries = []

    try:
        con.execute("SELECT 1 FROM 's3://bronze/bronze_sales_export.parquet' LIMIT 1")
        queries.append("""
            SELECT
                TRIM(id) AS transaction_id,
                CAST(datum AS DATE) AS date,
                TRIM(kundnamn) AS customer,
                CAST(netto_belopp AS DOUBLE) AS amount_sek,
                'pos_csv' AS source_type,
                _meta_source_file,
                _meta_ingested_at
            FROM 's3://bronze/bronze_sales_export.parquet'
        """)
    except Exception:
        pass

    try:
        con.execute("SELECT 1 FROM 's3://bronze/bronze_erp_database.parquet' LIMIT 1")
        queries.append("""
            WITH latest_cdc AS (
                SELECT *,
                    ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY cdc_timestamp DESC) AS rn
                FROM 's3://bronze/bronze_erp_database.parquet'
            )
            SELECT
                TRIM(order_id) AS transaction_id,
                CAST(order_date AS DATE) AS date,
                TRIM(customer_name) AS customer,
                CAST(net_amount AS DOUBLE) AS amount_sek,
                'sql_cdc' AS source_type,
                _meta_source_file,
                _meta_ingested_at
            FROM latest_cdc
            WHERE rn = 1 AND cdc_op != 'd'
        """)
    except Exception:
        pass

    if parsed_json.exists():
        queries.append(f"""
            SELECT
                TRIM(transaction_id) AS transaction_id,
                CAST(date AS DATE) AS date,
                TRIM(customer) AS customer,
                CAST(amount_sek AS DOUBLE) AS amount_sek,
                'invoice' AS source_type,
                _meta_source_file,
                _meta_ingested_at
            FROM read_json_auto('{parsed_json.as_posix()}')
        """)

    if not queries:
        raise RuntimeError("Ingen indata hittades för Silver-lagret.")

    union_sql = " UNION ALL ".join(queries)
    con.execute(f"""
        COPY (
            SELECT DISTINCT * FROM ({union_sql})
            WHERE transaction_id IS NOT NULL AND amount_sek IS NOT NULL
            ORDER BY date, transaction_id
        ) TO '{s3_silver_uri}' (FORMAT PARQUET);
    """)

    rows = con.execute(f"SELECT * FROM '{s3_silver_uri}'").fetchall()
    manifest = [
        "# Silver Layer Manifest (MinIO S3)",
        f"- S3 URI: {s3_silver_uri}",
        f"- Antal verifierade transaktioner: {len(rows)}",
        "\n## Verifierade rader"
    ]
    for r in rows:
        manifest.append(f"- {r}")

    (OUTPUT_DIR / "_manifest.md").write_text("\n".join(manifest), encoding="utf-8")
    print(f"Silver Parquet uppladdad till {s3_silver_uri} ({len(rows)} rader).")

if __name__ == "__main__":
    build_silver()
