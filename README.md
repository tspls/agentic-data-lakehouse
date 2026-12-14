# Agentic Data Lakehouse (MinIO + Apache Parquet + DuckDB + ICM)

En modellagnostisk Data Lakehouse-pipeline byggd med **Interpretable Context Methodology (ICM)**, **Agent Skills**, **MinIO (S3)** och **DuckDB**.

## Arkitekturöversikt
1. **Datakällor (`inbox/`):** Tar emot ostrukturerade fakturor (`.txt`, `.pdf`), tabeller (`.csv`, `.xlsx`) och simulerade CDC-databaser (`.db`).
2. **Bronze Layer (`s3://bronze/`):** Sparar oförändrad rådata i Apache Parquet tillsammans med spårbarhetskolumner (`_meta_ingested_at`, `_meta_source_file`, `_meta_file_hash`).
3. **Silver Layer (`s3://silver/`):** Tvättar data, deduplicerar CDC-ändringar och använder Agent Skills (`parse-unstructured-invoice`) för att tolka ostrukturerad fakturatext till ett enhetligt schema.
4. **Gold Layer (`s3://gold/`):** Kör deklarativa SQL-filer från `stages/03_gold_aggregation/models/` och synkar automatiskt vyerna till `bi-connectors/metabase_init.sql`.

## Så kör du lösningen steg för steg

### 1. Starta infrastruktur (MinIO + Metabase)
Starta Docker-containrarna i projektmappen:
    docker compose up -d

* **MinIO Konsol:** http://localhost:9001 (Inloggning: `admin` / `password123`)
* **Metabase BI:** http://localhost:3000 (Vänta ca 45 sekunder vid första uppstart)

### 2. Installera Python-beroenden
Installera paketen som krävs för DuckDB, Parquet och filinläsning:
    pip install -r requirements.txt

### 3. Kör pipelinen med valfri AI-agent
Starta din kodagent (t.ex. Claude Code, OpenAI Codex CLI, OpenCode eller Cline) i projektmappen och ge prompten:
> "Läs AGENTS.md och CONTEXT.md, och kör pipelinen steg för steg från Bronze till Gold."

### 4. Skapa nya affärsrapporter i Gold-lagret
Du har två sätt att skapa nya aggregerade tabeller utan att röra Python-koden:
* **Via AI-agent:** Be agenten: *"Använd skillen create-gold-mart för att skapa en guld-tabell som visar genomsnittligt ordervärde per kund."*
* **Manuellt:** Lägg en ny `.sql`-fil i `stages/03_gold_aggregation/models/` och kör `python stages/03_gold_aggregation/scripts/build_gold.py`.

### 5. Utforska resultatet i BI-verktyg
* **Metabase (http://localhost:3000):** Skapa ett konto, välj **Add database -> DuckDB**, ange `:memory:` som filnamn och klistra in innehållet från `bi-connectors/metabase_init.sql` under **Advanced options -> Init SQL**.
* **Power BI Desktop:** Välj **Hämta data -> Python-skript** och klistra in koden från `bi-connectors/powerbi_import.py`.
