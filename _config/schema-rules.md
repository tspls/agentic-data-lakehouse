# Måldatamodell (Silver Standard i s3://silver/transactions.parquet)
- transaction_id (VARCHAR): Unikt ID (t.ex. "INV-2026-88", "POS-101", "SQL-9001")
- date (DATE): ISO-format YYYY-MM-DD
- customer (VARCHAR): Normaliserat företagsnamn (versaler i början av varje ord)
- amount_sek (DOUBLE): Belopp exklusive moms. Om beloppet anges inklusive 25 % moms, dividera med 1.25.
- source_type (VARCHAR): "invoice", "excel_report", "pos_csv" eller "sql_cdc"
- _meta_source_file (VARCHAR): Originalfilens sökväg från Bronze
- _meta_ingested_at (VARCHAR): Tidpunkt för inläsning från Bronze
