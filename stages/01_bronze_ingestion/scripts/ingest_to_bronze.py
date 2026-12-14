import hashlib
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

sys.path.append(str(Path(__file__).resolve().parents[3]))
from _config.s3_helper import get_s3_connection

INBOX_DIR = Path("inbox")
OUTPUT_DIR = Path("stages/01_bronze_ingestion/output")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def get_file_hash(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def add_meta_df(df: pd.DataFrame, ingested_at: str, source_str: str, file_hash: str, batch_id: str) -> pd.DataFrame:
    for col in df.columns:
        df[col] = df[col].astype(str)
    df["_meta_ingested_at"] = ingested_at
    df["_meta_source_file"] = source_str
    df["_meta_file_hash"] = file_hash
    df["_meta_batch_id"] = batch_id
    return df

def ingest():
    con = get_s3_connection()
    batch_id = f"batch_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    ingested_at = datetime.now(timezone.utc).isoformat()
    manifest_lines = [
        "# Bronze Ingestion Manifest (MinIO S3)",
        f"- Batch ID: {batch_id}",
        f"- Tidpunkt (UTC): {ingested_at}",
        "\n## Skapade Parquet-filer i s3://bronze/"
    ]

    for file_path in sorted(INBOX_DIR.iterdir()):
        if file_path.name.startswith("."):
            continue
        ext = file_path.suffix.lower()
        file_hash = get_file_hash(file_path)
        source_str = str(file_path.as_posix())
        s3_uri = f"s3://bronze/bronze_{file_path.stem}.parquet"

        if ext == ".csv":
            df = pd.read_csv(file_path, dtype=str)
            df = add_meta_df(df, ingested_at, source_str, file_hash, batch_id)
            con.execute(f"COPY (SELECT * FROM df) TO '{s3_uri}' (FORMAT PARQUET);")
        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path, dtype=str)
            df = add_meta_df(df, ingested_at, source_str, file_hash, batch_id)
            con.execute(f"COPY (SELECT * FROM df) TO '{s3_uri}' (FORMAT PARQUET);")
        elif ext == ".pdf":
            reader = PdfReader(file_path)
            full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
            df = pd.DataFrame([{"raw_content": full_text}])
            df = add_meta_df(df, ingested_at, source_str, file_hash, batch_id)
            con.execute(f"COPY (SELECT * FROM df) TO '{s3_uri}' (FORMAT PARQUET);")
        elif ext == ".txt":
            raw_text = file_path.read_text(encoding="utf-8")
            df = pd.DataFrame([{"raw_content": raw_text}])
            df = add_meta_df(df, ingested_at, source_str, file_hash, batch_id)
            con.execute(f"COPY (SELECT * FROM df) TO '{s3_uri}' (FORMAT PARQUET);")
        elif ext in [".db", ".sqlite"]:
            sqlite_con = sqlite3.connect(file_path)
            df = pd.read_sql_query("SELECT * FROM orders_cdc", sqlite_con)
            sqlite_con.close()
            df = add_meta_df(df, ingested_at, source_str, file_hash, batch_id)
            con.execute(f"COPY (SELECT * FROM df) TO '{s3_uri}' (FORMAT PARQUET);")
        else:
            raise ValueError(f"Filformatet '{ext}' saknar stöd i ingest_to_bronze.py. Uppdatera skriptet!")

        row_count = con.execute(f"SELECT COUNT(*) FROM '{s3_uri}'").fetchone()[0]
        cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{s3_uri}'").fetchall()]
        manifest_lines.append(f"- {s3_uri} ({row_count} rader) — Kolumner: {', '.join(cols)}")

    (OUTPUT_DIR / "_manifest.md").write_text("\n".join(manifest_lines), encoding="utf-8")
    print("Bronze ingestion klar. Se output/_manifest.md.")

if __name__ == "__main__":
    ingest()
