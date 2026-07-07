<p align="center">
  <h1 align="center">Data Analysis Portfolio</h1>
  <p align="center">
    End-to-end data pipeline &mdash; SQL &bull; Python &bull; Bash &bull; Real Data
  </p>
  <p align="center">
    <a href="https://github.com/amori27/data-analysis-portfolio/actions/workflows/ci.yml">
      <img src="https://github.com/amori27/data-analysis-portfolio/actions/workflows/ci.yml/badge.svg" alt="CI">
    </a>
    <a href="https://python.org">
      <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python" alt="Python">
    </a>
    <a href="https://sqlite.org">
      <img src="https://img.shields.io/badge/database-SQLite-003B57?logo=sqlite" alt="SQLite">
    </a>
    <a href="https://plotly.com">
      <img src="https://img.shields.io/badge/visualization-Plotly-3cb371?logo=plotly" alt="Plotly">
    </a>
    <a href="LICENSE">
      <img src="https://img.shields.io/badge/license-MIT-yellow" alt="License">
    </a>
    <img src="https://img.shields.io/badge/tests-13%2F13-passing-brightgreen" alt="Tests">
  </p>
</p>

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Datasets](#datasets)
- [SQL Capabilities](#sql-capabilities)
- [Analyses](#analyses)
- [Step-by-Step Guide](#step-by-step-guide)
- [CLI Reference](#cli-reference)
- [Output](#output)
- [Sample SQL](#sample-sql)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [License](#license)

---

## Overview

This project demonstrates **end-to-end data analysis engineering**: acquiring real-world data, storing it in a relational database, querying with advanced SQL, analyzing with Python, and generating interactive visualizations. Everything is automated with Bash scripts and a Makefile.

```
  COVID-19 Data (Our World in Data) ─┐
                                     ├── SQLite Database ── Python Engine ── Plotly Charts ── HTML Report
  Business Data (simulated) ─────────┘       ▲
                                             │
                                        Bash Scripts (download, seed, analyze, report)
```

**Key capabilities:**
- Real COVID-19 dataset from Our World in Data (100k+ rows)
- 10,000 realistic business transactions across 6 product categories
- 500 customers across 10 countries with 4 segments
- 12 interactive Plotly visualizations
- SQL queries demonstrating window functions, CTEs, RFM, cohort analysis
- Full CLI with seed, analyze, report, and interactive query modes

---

## Datasets

| Dataset | Source | Type | Volume |
|---------|--------|------|--------|
| COVID-19 | Our World in Data | Real | 100,000+ rows — cases, deaths, vaccinations by country |
| Sales Transactions | Synthetic generation | Simulated | 10,000 orders with realistic purchasing patterns |
| Products | 6 categories × 20+ subcategories | Simulated | 140 SKUs with cost/price margins |
| Customers | 10 countries, 4 segments | Simulated | 500 profiles with signup dates |

> **Note:** The COVID-19 dataset is fetched live from [Our World in Data](https://ourworldindata.org/coronavirus). If no internet is available, the pipeline falls back to business data only.

---

## SQL Capabilities

| Technique | Usage | Example Query |
|-----------|-------|---------------|
| **Window Functions** | Moving averages, running totals | `AVG(cases) OVER (PARTITION BY location ORDER BY month ROWS 2 PRECEDING)` |
| **Common Table Expressions** | Modular multi-step queries | `WITH monthly AS (...), ranked AS (...) SELECT ...` |
| **NTILE** | Customer scoring and segmentation | `NTILE(5) OVER (ORDER BY monetary ASC)` |
| **LAG / LEAD** | Month-over-month growth | `(revenue - LAG(revenue) OVER (ORDER BY month)) / LAG` |
| **RANK / DENSE_RANK** | Top-N product performance | `RANK() OVER (ORDER BY revenue DESC)` |
| **JULIANDAY** | Recency and cohort period calculation | `JULIANDAY('now') - JULIANDAY(sale_date)` |
| **STRFTIME** | Date truncation for monthly aggregation | `STRFTIME('%Y-%m', sale_date)` |
| **CASE Expressions** | Dynamic segment assignment | `CASE WHEN recency >= 4 AND frequency >= 4 THEN 'Champions' ... END` |
| **Foreign Keys** | Referential integrity across 4 tables | `FOREIGN KEY (customer_id) REFERENCES customers(customer_id)` |
| **Composite Indexes** | Query performance optimization | `CREATE INDEX idx_sales_date ON sales(sale_date)` |

---

## Analyses

### COVID-19 Pandemic
| Analysis | Description |
|----------|-------------|
| Monthly Trends | 3-month moving average of confirmed cases for 8 major economies |
| Global Impact | Top 20 countries ranked by cases and deaths per 100k population |
| Economic Correlation | GDP per capita vs case fatality rate across continents |

### Sales Performance
| Analysis | Description |
|----------|-------------|
| Revenue Trends | Monthly revenue with MoM growth rate and active customer count |
| Product Rankings | Top 20 products by revenue with gross profit and margin percentage |
| Category Profitability | Revenue vs margin trade-off across 6 product categories |
| Payment Analysis | Distribution of revenue and transaction count by payment method |
| Cohort Retention | Monthly cohort retention heatmap over 12 periods |

### Customer Intelligence
| Analysis | Description |
|----------|-------------|
| RFM Segmentation | 8-segment customer classification (Champions, At Risk, Lost, etc.) |
| Lifetime Value | Total spend, order frequency, avg order value by customer |
| Country Distribution | Revenue, customer count, and avg order value by country |

---

## Step-by-Step Guide

### Prerequisites

```
Python 3.10+
pip
```

### Step 1: Clone

```bash
git clone https://github.com/amori27/data-analysis-portfolio.git
cd data-analysis-portfolio
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

<details>
<summary>What gets installed</summary>

```
pandas     — data manipulation
numpy      — numerical computing
plotly     — interactive visualizations
requests   — HTTP data downloads
pytest     — test framework
```

</details>

### Step 3: Seed the Database

Downloads the live COVID-19 dataset (if internet available) and generates realistic business data.

```bash
python -m src.main seed
```

Expected output:

```
Creating database schema...
Downloading COVID data from https://covid.ourworldindata.org/data/owid-covid-data.csv...
Loaded 386,412 COVID data rows
Generating products...     Inserted 140 products
Generating customers...    Inserted 500 customers
Generating sales...        Inserted 10,000 sales
Database seeded at data/analysis.db
```

### Step 4: Run Analyses

Executes all SQL queries and generates interactive Plotly charts.

```bash
python -m src.main analyze all
```

Expected output:

```
COVID-19 ANALYSIS
  Monthly trends:   8 countries × 31 months
  Top countries:    20 records
  GDP correlation:  100+ countries

SALES ANALYSIS
  Revenue trends:   31 months
  Top products:     20 products
  Category perf:    6 categories
  Payment methods:  5 methods
  Cohorts:          500 records

CUSTOMER ANALYSIS
  CLV:              20 customers
  RFM segments:     7 segments
```

### Step 5: Generate Report

Creates a self-contained HTML report with all visualizations embedded.

```bash
python -m src.main report
```

Open `reports/data_analysis_report.html` in your browser.

### Step 6: Run Tests (optional)

```bash
python -m pytest tests/ -v
```

Expected output:

```
tests/test_database.py::test_schema_creation      PASSED
tests/test_database.py::test_product_insert        PASSED
tests/test_database.py::test_complex_query         PASSED
tests/test_analyses.py::test_revenue_trends_query  PASSED
... (13/13 passing)
```

### One-Command Pipeline

```bash
bash scripts/run_analysis.sh
```

This runs steps 3 &mdash; 5 sequentially with progress output.

### Interactive SQL Mode

```bash
python -m src.main query
```

```
Connected to data/analysis.db
Enter SQL queries (empty line to exit):
> SELECT segment, COUNT(*) AS count, ROUND(AVG(total_amount), 2) AS avg_spent
> FROM customers c JOIN sales s ON c.customer_id = s.customer_id
> GROUP BY segment ORDER BY avg_spent DESC;
```

---

## CLI Reference

| Command | Action |
|---------|--------|
| `python -m src.main seed` | Download real data + generate business data + populate database |
| `python -m src.main analyze` | Run all analyses and generate Plotly charts |
| `python -m src.main analyze covid` | COVID-19 analysis only |
| `python -m src.main analyze sales` | Sales analysis only |
| `python -m src.main analyze customers` | Customer analysis only |
| `python -m src.main report` | Full analysis + interactive HTML report |
| `python -m src.main query` | Interactive SQL query shell |
| `python -m src.main download` | Download raw datasets only |

### Makefile Targets

| Target | Action |
|--------|--------|
| `make setup` | Install dependencies |
| `make seed` | Seed the database |
| `make analyze` | Run all analyses |
| `make report` | Generate HTML report |
| `make all` | Full pipeline |
| `make test` | Run test suite |
| `make clean` | Remove database, outputs, and caches |

---

## Output

```
output/
├── covid_monthly_trends.html     3-month moving average by country
├── covid_top_countries.html       Top 20 by cases/deaths per 100k
├── covid_gdp_correlation.html     GDP vs CFR scatter plot
├── revenue_trends.html            Monthly revenue + MoM growth
├── top_products.html              Top 20 products by revenue
├── category_performance.html      Revenue vs margin by category
├── payment_methods.html           Payment distribution pie charts
├── country_distribution.html      Revenue by country
├── cohort_retention.html          Cohort retention heatmap
├── rfm_segments.html              RFM segment metrics
└── results.json                   All results as structured JSON

reports/
└── data_analysis_report.html      Full report with all charts
```

All charts are **interactive Plotly HTML** &mdash; pan, zoom, hover for details.

---

## Sample SQL

### Revenue Trends with Month-over-Month Growth

```sql
WITH monthly_revenue AS (
    SELECT
        STRFTIME('%Y-%m', sale_date) AS month,
        SUM(total_amount) AS revenue,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM sales
    GROUP BY month
)
SELECT
    month,
    revenue,
    LAG(revenue) OVER (ORDER BY month) AS prev_month,
    ROUND((revenue - LAG(revenue) OVER (ORDER BY month))
        / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 2) AS mom_growth_pct,
    active_customers
FROM monthly_revenue
ORDER BY month;
```

### RFM Customer Segmentation

```sql
WITH rfm AS (
    SELECT
        customer_id,
        JULIANDAY('2026-07-07') - JULIANDAY(MAX(sale_date)) AS recency,
        COUNT(DISTINCT sale_id) AS frequency,
        SUM(total_amount) AS monetary
    FROM sales
    GROUP BY customer_id
),
scores AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS monetary_score
    FROM rfm
)
SELECT
    CASE
        WHEN recency_score >= 4 AND frequency_score >= 4 THEN 'Champions'
        WHEN recency_score >= 4 AND frequency_score >= 2 THEN 'Loyal Customers'
        WHEN recency_score >= 3 AND frequency_score >= 3 THEN 'Potential Loyalists'
        WHEN recency_score >= 4 AND frequency_score <= 1 THEN 'New Customers'
        WHEN recency_score <= 2 AND frequency_score >= 4 THEN 'At Risk'
        WHEN recency_score <= 2 AND frequency_score >= 2 THEN 'Needs Attention'
        WHEN recency_score <= 1 AND frequency_score <= 1 THEN 'Lost'
        ELSE 'Others'
    END AS segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(monetary), 2) AS avg_spent,
    ROUND(AVG(frequency), 1) AS avg_orders
FROM scores
GROUP BY segment
ORDER BY customer_count DESC;
```

---

## Project Structure

```
data-analysis-portfolio/
│
├── src/                          # Python source code
│   ├── main.py                   # CLI entry point
│   │
│   └── database/
│       ├── connection.py         # SQLite connection, cursor factory
│       ├── schema.py             # Table definitions, indexes, constraints
│       ├── queries.py            # 12 analytical SQL queries
│       └── seed.py               # Data download + synthetic generation
│
├── scripts/                      # Bash automation
│   ├── setup.sh                  # Dependency installation
│   ├── download_data.sh          # Dataset downloader
│   └── run_analysis.sh           # Full pipeline orchestrator
│
├── tests/                        # Test suite
│   ├── test_database.py          # Schema, FK, index, and query tests
│   ├── test_analyses.py          # Analytical query validation
│   └── test_cli.py               # CLI entry point test
│
├── .github/workflows/ci.yml      # GitHub Actions CI pipeline
├── Makefile                      # Convenience targets
├── requirements.txt              # Python dependencies
└── .env.example                  # Configuration template
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Language | Python 3.10+ | Analysis engine, CLI, data generation |
| Database | SQLite 3 | Relational storage with WAL mode |
| Analysis | Pandas, NumPy, SQL | Data transformation and computation |
| Visualization | Plotly | Interactive HTML charts (12 types) |
| Automation | Bash, Makefile | Pipeline orchestration |
| Testing | Pytest, Coverage | 13 tests, schema through queries |
| Linting | Ruff, Mypy | Code quality and type checking |
| CI/CD | GitHub Actions | Automated test matrix (3.10/3.11/3.12) |
| Data Source | Our World in Data | Real COVID-19 epidemiological data |

---

## License

MIT License — see [LICENSE](LICENSE).

---

**Ameer Asaad** &mdash; [GitHub](https://github.com/amori27) &middot; [LinkedIn](https://linkedin.com/in/amirasaad-ai)
