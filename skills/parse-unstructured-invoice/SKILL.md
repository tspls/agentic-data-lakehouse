---
name: parse-unstructured-invoice
description: Extraherar strukturerad fakturadata från ostrukturerade fakturatexter (från PDF eller TXT) i Bronze-lagret. Använd denna skill i Silver-steget när en Bronze-tabell innehåller kolumnen raw_content.
---
# Instruktioner för fakturatolkning
1. Kör ett Python-kommando med _config/s3_helper.py för att läsa ut raw_content, _meta_source_file och _meta_ingested_at från alla filer i s3://bronze/ som har kolumnen raw_content.
2. Extrahera fakturanummer, datum (YYYY-MM-DD), normaliserat kundnamn och belopp exklusive moms (dividera med 1.25 om beloppet är inkl. 25 % moms).
3. Spara en JSON-lista med objekten i stages/02_silver_cleaning/output/_parsed_unstructured.json.
