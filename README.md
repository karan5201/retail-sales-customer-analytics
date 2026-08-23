# Retail Sales & Customer Segmentation Analytics

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![SQL](https://img.shields.io/badge/Core-SQL-lightgrey)

*BI pipeline: raw sales export → SQL data mart → SQL business logic (RFM segmentation, cohort retention) → findings. No app layer — the deliverable is the analysis.*

![Revenue trend](assets/revenue_trend.png)

## 🇬🇧 English

### Business problem
A retail company wants to know where revenue comes from, which customers are most valuable, and which are at risk of churning — starting from a raw, messy transaction export.

### What's here
- **Data**: 26 months of synthetic retail transactions (~39K rows, 800 customers, 60 SKUs), with realistic issues built in — duplicates, missing IDs, price typos, returns.
- **SQL data mart** (`sql/schema.sql`): star schema — `fact_sales`, `dim_customers`, `dim_products`.
- **Business logic, in SQL** (`sql/business_logic_rfm_segmentation.sql`, `sql/business_logic_cohort_retention.sql`): RFM customer segmentation and monthly cohort retention, no external tool needed to run them.
- **Cleaning** (`scripts/01_data_cleaning.py`): documents every fix made, outputs `data_quality_report.json`.
- **Findings** (`findings.md`): what the numbers mean, written for a stakeholder, not a dev.

### Key findings
- ~€8.5M gross revenue over 26 months, ~2% return rate.
- "Champions" and "Loyal Customers" are a minority of customers but drive most of the revenue — classic 80/20.
- Retention drops fastest in the first 2 months after signup — that's where a retention campaign pays off most.

### Tools
SQL is the core (portable across SQLite/Postgres/Snowflake). Python is only used for data generation and the cleaning pass.

### Structure
```
data/       raw + cleaned data, generation script
sql/        schema + business logic views
scripts/    cleaning script
findings.md business conclusions
```

### Notes on the data
Synthetically generated for portfolio purposes — no real customer or company data.

---

## 🇩🇪 Deutsch

### Geschäftliches Problem
Ein Einzelhandelsunternehmen möchte wissen, woher der Umsatz kommt, welche Kunden am wertvollsten sind und welche abwanderungsgefährdet sind — ausgehend von einem rohen, unvollständigen Transaktionsexport.

### Projektinhalt
- **Daten**: 26 Monate synthetischer Transaktionen (~39.000 Zeilen, 800 Kunden, 60 Produkte) mit eingebauten Datenqualitätsproblemen.
- **SQL-Datenmodell** (`sql/schema.sql`): Star-Schema.
- **Business-Logik in SQL** (`sql/business_logic_rfm_segmentation.sql`, `sql/business_logic_cohort_retention.sql`): RFM-Segmentierung und Kohorten-Retention, läuft ohne externes Tool.
- **Datenbereinigung** (`scripts/01_data_cleaning.py`): dokumentiert jede Korrektur.
- **Ergebnisse** (`findings.md`): Erkenntnisse für Stakeholder aufbereitet.

### Wichtigste Erkenntnisse
- ca. 8,5 Mio. € Bruttoumsatz über 26 Monate, ca. 2 % Retourenquote.
- "Champions" und "Loyal Customers" erwirtschaften den Großteil des Umsatzes trotz kleinerer Kundenzahl.
- Kundenbindung sinkt in den ersten 2 Monaten am stärksten — dort wirkt eine Retention-Kampagne am besten.

### Hinweis zu den Daten
Synthetisch generiert, ausschließlich für Portfolio-Zwecke.
