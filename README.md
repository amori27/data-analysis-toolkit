# Data Analysis Portfolio

[![CI](https://github.com/amori27/data-analysis-portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/amori27/data-analysis-portfolio/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![SQLite](https://img.shields.io/badge/database-SQLite-blue)](https://sqlite.org)
[![Plotly](https://img.shields.io/badge/visualization-Plotly-3cb371)](https://plotly.com)

End-to-end data analysis pipeline using **real-world data**, **SQL** for querying, **Bash** for automation, and **Python** for analysis and visualization.

```
┌─────────────┐    ┌──────────────┐    ┌───────────┐    ┌──────────────┐
│ Real Data   │───→│ SQLite       │───→│ Python    │───→│ Interactive  │
│ (COVID-19,  │    │ Database     │    │ Analysis  │    │ Charts &     │
│  Business)  │    │ (SQL queries)│    │ Engine    │    │ HTML Report  │
└─────────────┘    └──────────────┘    └───────────┘    └──────────────┘
```

## Data Sources

| Dataset | Source | Type | Records |
|---------|--------|------|---------|
| COVID-19 | Our World in Data | Real | 100,000+ rows |
| Sales Transactions | Generated (realistic patterns) | Simulated | 10,000 rows |
| Products | Generated (6 categories) | Simulated | 250+ products |
| Customers | Generated (10 countries) | Simulated | 500 customers |

## SQL Features Demonstrated

- **Window Functions**: Moving averages, running totals, `ROW_NUMBER`, `LAG`, `NTILE`
- **Common Table Expressions (CTEs)**: Modular query composition
- **Complex Joins**: Multi-table aggregations with foreign keys
- **Date/Time Functions**: `STRFTIME`, `JULIANDAY` for cohort analysis
- **Conditional Logic**: `CASE` statements for segmentation
- **Subqueries**: Nested queries for ranking and filtering
- **Windowed Aggregates**: `PARTITION BY` for grouped calculations

## Analyses

### COVID-19
- **Monthly Trends**: 3-month moving average of cases for major countries
- **Global Comparison**: Cases and deaths per 100k population (top 20)
- **GDP Correlation**: Economic indicators vs case fatality rate

### Sales
- **Revenue Trends**: Month-over-month growth with active customer tracking
- **Top Products**: Revenue-ranked products with profit margin analysis
- **Category Performance**: Revenue vs margin by product category
- **Payment Methods**: Distribution analysis across transaction methods
- **Cohort Retention**: Monthly cohort retention heatmap

### Customers
- **RFM Segmentation**: Recency, Frequency, Monetary analysis with 8 segments
- **Customer Lifetime Value**: Total spend, order frequency, value tiering
- **Country Distribution**: Revenue and customer metrics by region

## Quick Start

```bash
# Clone
git clone https://github.com/amori27/data-analysis-portfolio.git
cd data-analysis-portfolio

# Full pipeline (one command)
bash scripts/run_analysis.sh

# Or step by step:
bash scripts/setup.sh
source .venv/bin/activate
bash scripts/download_data.sh
python -m src.main seed
python -m src.main analyze all
python -m src.main report
```

## CLI Usage

```bash
python -m src.main seed      # Download real COVID data + generate business data
python -m src.main analyze   # Run all analyses and generate Plotly charts
python -m src.main report    # Generate interactive HTML report
python -m src.main query     # Interactive SQL mode
```

## Output

```
output/
├── covid_monthly_trends.html
├── covid_top_countries.html
├── covid_gdp_correlation.html
├── revenue_trends.html
├── top_products.html
├── category_performance.html
├── payment_methods.html
├── country_distribution.html
├── cohort_retention.html
├── rfm_segments.html
└── results.json

reports/
└── data_analysis_report.html   (full report with all charts)
```

## Sample SQL

```sql
-- RFM Customer Segmentation
WITH rfm AS (
    SELECT customer_id,
        JULIANDAY('2026-07-07') - JULIANDAY(MAX(sale_date)) AS recency,
        COUNT(DISTINCT sale_id) AS frequency,
        SUM(total_amount) AS monetary
    FROM sales GROUP BY customer_id
),
scores AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score
    FROM rfm
)
SELECT CASE
    WHEN recency_score >= 4 AND frequency_score >= 4 THEN 'Champions'
    WHEN recency_score >= 4 AND frequency_score >= 2 THEN 'Loyal Customers'
    ELSE 'Others'
END AS segment, COUNT(*) AS count
FROM scores GROUP BY segment;
```

## Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| Database | SQLite 3 |
| Analysis | Pandas, NumPy, SQL |
| Visualization | Plotly (interactive HTML) |
| Automation | Bash, Makefile |
| Testing | Pytest, Coverage |
| Linting | Ruff, Mypy |
| CI/CD | GitHub Actions |
| Data Source | Our World in Data (real COVID-19 data) |

## Project Structure

```
data-analysis-portfolio/
├── src/
│   ├── main.py              # CLI entry point
│   └── database/
│       ├── connection.py    # SQLite connection management
│       ├── schema.py        # Database schema definitions
│       ├── queries.py       # SQL query library
│       └── seed.py          # Data download and generation
├── scripts/
│   ├── setup.sh             # Environment setup
│   ├── download_data.sh     # Dataset downloader
│   └── run_analysis.sh      # Full pipeline automation
├── tests/
│   ├── test_database.py     # Schema and data integrity tests
│   └── test_analyses.py     # Query validation tests
├── .github/workflows/ci.yml # CI pipeline
└── requirements.txt
```

## License

MIT License — see [LICENSE](LICENSE).

## Author

**Ameer Asaad** — [GitHub](https://github.com/amori27) | [LinkedIn](https://linkedin.com/in/amirasaad-ai)
