# Retail Sales & Customer Segmentation Analytics

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B)

*End-to-end BI project: SQL data mart → Python data cleaning & RFM/cohort analysis → interactive Streamlit dashboard.*

> **Resume summary (STAR):** Built an end-to-end retail analytics pipeline (SQL → Python → Streamlit) cleaning 39K+ transactions, segmenting customers via RFM analysis, and surfacing revenue-driving customer segments through an interactive dashboard — identifying that under 30% of customers drove the majority of revenue.

![Revenue trend](assets/revenue_trend.png)

## 🇬🇧 English

### Business problem
A retail company wants to understand where revenue is coming from, which customers are most valuable, and which customers are at risk of churning — using only its raw, imperfect transaction export.

### What this project does
- **Data**: 26 months of synthetic but realistic retail transactions (~39K rows, 800 customers, 60 SKUs, 6 categories, 2 sales channels, 6 countries), generated with intentional data-quality issues (duplicates, missing IDs, price typos, returns).
- **SQL**: a proper star-schema data mart (`fact_sales`, `dim_customers`, `dim_products`) with example analytical queries (`sql/`).
- **Python**:
  - `scripts/01_data_cleaning.py` — documents and fixes every data-quality issue, outputs an auditable `data_quality_report.json`.
  - `scripts/02_rfm_cohort_analysis.py` — RFM (Recency/Frequency/Monetary) customer segmentation and monthly cohort retention analysis.
- **Dashboard** (`dashboard/app.py`, Streamlit + Plotly): revenue KPIs, sales trend, category breakdown, RFM segment distribution and revenue share, cohort retention heatmap, top products — all filterable by category/channel/country.

### Key findings (on the synthetic dataset)
- ~€8.5M gross revenue across 26 months, ~2% return rate.
- Customer base splits into 7 RFM segments; "Champions" and "Loyal Customers" together drive the majority of revenue despite being a minority of customers — a common 80/20 pattern worth flagging to stakeholders.
- Retention drops fastest in the first 2 months after signup, which is where a retention campaign would have the highest ROI.

### Tech stack
Python (pandas, numpy), SQL (SQLite-compatible schema, portable to Postgres/Snowflake), Streamlit, Plotly.

### How to run locally
```bash
pip install -r requirements.txt
python data/generate_data.py
python scripts/01_data_cleaning.py
python scripts/02_rfm_cohort_analysis.py
streamlit run dashboard/app.py
```

### Live demo
Deployed on Streamlit Community Cloud: **[add your link here after deploying](https://share.streamlit.io)**

### Project structure
```
data/       raw + cleaned data, generation script
sql/        star-schema DDL + example analytical queries
scripts/    cleaning, RFM/cohort analysis, preview export
dashboard/  Streamlit app
assets/     chart previews used in this README
```

### Notes on the data
All data is synthetically generated (see `data/generate_data.py`) for portfolio purposes — no real customer or company data is used.

---

## 🇩🇪 Deutsch

### Geschäftliches Problem
Ein Einzelhandelsunternehmen möchte verstehen, woher der Umsatz kommt, welche Kunden am wertvollsten sind und welche Kunden abwanderungsgefährdet sind — ausgehend von einem rohen, unvollständigen Transaktionsexport.

### Projektinhalt
- **Daten**: 26 Monate synthetischer, aber realistischer Einzelhandelstransaktionen (~39.000 Zeilen, 800 Kunden, 60 Produkte, 6 Kategorien, 2 Vertriebskanäle, 6 Länder) mit absichtlich eingebauten Datenqualitätsproblemen (Duplikate, fehlende IDs, Preisfehler, Retouren).
- **SQL**: ein Star-Schema-Datenmodell (`fact_sales`, `dim_customers`, `dim_products`) mit Beispiel-Analysequeries.
- **Python**: Datenbereinigung mit dokumentiertem Qualitätsbericht sowie RFM-Segmentierung (Recency/Frequency/Monetary) und Kohorten-Retentionsanalyse.
- **Dashboard**: interaktives Streamlit/Plotly-Dashboard mit Umsatz-KPIs, Trends, Kategorie-Aufschlüsselung, Kundensegmenten und Retention-Heatmap.

### Wichtigste Erkenntnisse
- ca. 8,5 Mio. € Bruttoumsatz über 26 Monate, ca. 2 % Retourenquote.
- "Champions" und "Loyal Customers" erwirtschaften den Großteil des Umsatzes trotz kleinerer Kundenzahl (klassisches 80/20-Muster).
- Die Kundenbindung sinkt in den ersten 2 Monaten nach Anmeldung am stärksten — hier hätte eine Retention-Kampagne den größten Effekt.

### Technologie-Stack
Python (pandas, numpy), SQL, Streamlit, Plotly.

### Lokale Ausführung
```bash
pip install -r requirements.txt
python data/generate_data.py
python scripts/01_data_cleaning.py
python scripts/02_rfm_cohort_analysis.py
streamlit run dashboard/app.py
```

### Hinweis zu den Daten
Alle Daten sind synthetisch generiert (siehe `data/generate_data.py`) und dienen ausschließlich Portfolio-Zwecken.
