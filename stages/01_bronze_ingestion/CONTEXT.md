# Stage 1: Bronze Ingestion
## Inputs
- Layer 4 (Working): ../../inbox/
- Layer 3 (Tooling): scripts/ingest_to_bronze.py & ../../_config/s3_helper.py

## Process
1. Kontrollera filerna i ../../inbox/.
2. Hybrid-regel: Kör python stages/01_bronze_ingestion/scripts/ingest_to_bronze.py. Om en ny filtyp dyker upp som skriptet inte stöder, uppdatera skriptet först så att rådatan sparas helt oförändrad med _meta_-kolumner i s3://bronze/.
3. Läs output/_manifest.md för att verifiera uppladdningen.

## Outputs
- s3://bronze/bronze_*.parquet
- stages/01_bronze_ingestion/output/_manifest.md
