# Stage 2: Silver Cleaning & Normalization
## Inputs
- Layer 3 (Reference): ../../_config/schema-rules.md
- Layer 3 (Skill): ../../skills/parse-unstructured-invoice/SKILL.md
- Layer 3 (Tooling): scripts/build_silver.py & ../../_config/s3_helper.py
- Layer 4 (Working): ../01_bronze_ingestion/output/_manifest.md

## Process
1. Läs ../01_bronze_ingestion/output/_manifest.md.
2. För Bronze-filer med raw_content (t.ex. PDF eller TXT), aktivera skillen parse-unstructured-invoice för att extrahera datan till output/_parsed_unstructured.json.
3. Hybrid-regel: Kontrollera scripts/build_silver.py. Om nya strukturerade tabeller lagts till i s3://bronze/, uppdatera skriptet så att alla källor normaliseras och slås ihop i s3://silver/transactions.parquet.
4. Kör python stages/02_silver_cleaning/scripts/build_silver.py.

## Outputs
- s3://silver/transactions.parquet
- stages/02_silver_cleaning/output/_manifest.md
