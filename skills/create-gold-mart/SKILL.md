---
name: create-gold-mart
description: Skapar en ny deklarativ SQL-modell för Gold-lagret baserat på en affärsfråga och kör byggmotorn.
---
# Instruktioner för att skapa en ny Gold-modell
1. Inspektera tillgängliga kolumner i Silver-lagret genom att läsa `_config/schema-rules.md` eller köra `DESCRIBE SELECT * FROM 's3://silver/transactions.parquet';` via `_config/s3_helper.py`.
2. Skriv en ren, körbar DuckDB SQL-fråga (utan avslutande semikolon) som läser från `'s3://silver/transactions.parquet'` och sparar den i `stages/03_gold_aggregation/models/<beskrivande_tabellnamn>.sql`.
3. Kör `python stages/03_gold_aggregation/scripts/build_gold.py` för att verifiera att SQL-frågan kompilerar och laddas upp till `s3://gold/<beskrivande_tabellnamn>.parquet`.
4. Kontrollera resultatet i `stages/03_gold_aggregation/output/_manifest.md`.
