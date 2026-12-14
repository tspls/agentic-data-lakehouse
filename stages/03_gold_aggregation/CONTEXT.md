# Stage 3: Gold Aggregation (Declarative SQL)
## Inputs
- Layer 4 (Working): `../02_silver_cleaning/output/_manifest.md`
- Layer 3 (Models): `models/*.sql`
- Layer 3 (Tooling): `scripts/build_gold.py` & `../../_config/s3_helper.py`
- Layer 3 (Skill): `../../skills/create-gold-mart/SKILL.md`

## Process
1. Läs `../02_silver_cleaning/output/_manifest.md`.
2. Om användaren efterfrågat en ny analys eller rapport, aktivera skillen `create-gold-mart` för att skapa en ny `.sql`-fil i `models/`.
3. Kör `python stages/03_gold_aggregation/scripts/build_gold.py` för att bygga alla `.sql`-modeller till `s3://gold/*.parquet`.
4. Läs `output/_manifest.md` och uppdatera `output/gold_summary.md`.

## Outputs
- `s3://gold/*.parquet`
- `stages/03_gold_aggregation/output/_manifest.md`
- `stages/03_gold_aggregation/output/gold_summary.md`
