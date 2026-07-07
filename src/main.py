import argparse
import json
import logging
import sys
from pathlib import Path

from src.database.connection import get_connection, DB_PATH
from src.database.schema import FULL_SCHEMA
from src.database.seed import download_covid_data, load_covid_data, seed_database
from src.analyses.covid_analysis import (
    run_monthly_trends, run_top_countries, run_gdp_correlation,
)
from src.analyses.sales_analysis import (
    run_revenue_trends, run_top_products, run_category_performance,
    run_payment_analysis, run_country_distribution, run_cohort_analysis,
)
from src.analyses.customer_analysis import (
    run_clv_analysis, run_rfm_analysis,
)
from src.visualization.charts import (
    plot_covid_monthly_trends, plot_covid_top_countries, plot_covid_gdp,
    plot_revenue_trends, plot_top_products, plot_category_performance,
    plot_payment_methods, plot_cohort_retention, plot_rfm_segments,
    plot_country_distribution,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "output"
REPORTS_DIR = ROOT / "reports"


def cmd_download(args):
    data_dir = ROOT / "data"
    csv_path = download_covid_data(data_dir)
    print(f"COVID data: {csv_path}")
    print("Sales/customer data will be generated during analysis.")


def cmd_initdb(args):
    conn = get_connection()
    from src.database.connection import execute_script
    execute_script(conn, FULL_SCHEMA)
    conn.close()
    print(f"Database initialized at {DB_PATH}")


def cmd_seed(args):
    conn = get_connection()
    data_dir = ROOT / "data"
    seed_database(conn, data_dir)
    conn.close()
    print(f"Database seeded at {DB_PATH}")


def cmd_analyze(args):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_connection()

    results = {}

    if args.analysis in ("covid", "all"):
        logger.info("=" * 50)
        logger.info("COVID-19 ANALYSIS")
        logger.info("=" * 50)

        monthly = run_monthly_trends(conn)
        results["covid_monthly_trends"] = monthly
        plot_covid_monthly_trends(monthly, OUTPUT_DIR)

        top = run_top_countries(conn)
        results["covid_top_countries"] = top
        plot_covid_top_countries(top, OUTPUT_DIR)

        gdp = run_gdp_correlation(conn)
        results["covid_gdp_correlation"] = gdp
        plot_covid_gdp(gdp, OUTPUT_DIR)

    if args.analysis in ("sales", "all"):
        logger.info("=" * 50)
        logger.info("SALES ANALYSIS")
        logger.info("=" * 50)

        revenue = run_revenue_trends(conn)
        results["revenue_trends"] = revenue
        plot_revenue_trends(revenue, OUTPUT_DIR)

        products = run_top_products(conn)
        results["top_products"] = products
        plot_top_products(products, OUTPUT_DIR)

        categories = run_category_performance(conn)
        results["category_performance"] = categories
        plot_category_performance(categories, OUTPUT_DIR)

        payments = run_payment_analysis(conn)
        results["payment_methods"] = payments
        plot_payment_methods(payments, OUTPUT_DIR)

        countries = run_country_distribution(conn)
        results["country_distribution"] = countries
        plot_country_distribution(countries, OUTPUT_DIR)

        cohorts = run_cohort_analysis(conn)
        results["cohort_retention"] = cohorts
        plot_cohort_retention(cohorts, OUTPUT_DIR)

    if args.analysis in ("customers", "all"):
        logger.info("=" * 50)
        logger.info("CUSTOMER ANALYSIS")
        logger.info("=" * 50)

        clv = run_clv_analysis(conn)
        results["customer_lifetime_value"] = clv

        rfm = run_rfm_analysis(conn)
        results["rfm_segments"] = rfm
        plot_rfm_segments(rfm, OUTPUT_DIR)

    conn.close()

    json_path = OUTPUT_DIR / "results.json"
    with open(json_path, "w") as f:
        serializable = {}
        for k, v in results.items():
            if v:
                serializable[k] = v
        json.dump(serializable, f, indent=2, default=str)
    logger.info(f"Results saved to {json_path}")

    print(f"\nAnalysis complete. Charts saved in: {OUTPUT_DIR}")
    print(f"JSON results: {json_path}")


def cmd_report(args):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    conn = get_connection()

    logger.info("Generating full analysis report...")
    results = {}

    monthly = run_monthly_trends(conn)
    results["covid_monthly_trends"] = monthly
    plot_covid_monthly_trends(monthly, OUTPUT_DIR)

    top = run_top_countries(conn)
    results["covid_top_countries"] = top
    plot_covid_top_countries(top, OUTPUT_DIR)

    gdp = run_gdp_correlation(conn)
    results["covid_gdp_correlation"] = gdp
    plot_covid_gdp(gdp, OUTPUT_DIR)

    revenue = run_revenue_trends(conn)
    results["revenue_trends"] = revenue
    plot_revenue_trends(revenue, OUTPUT_DIR)

    products = run_top_products(conn)
    results["top_products"] = products
    plot_top_products(products, OUTPUT_DIR)

    categories = run_category_performance(conn)
    results["category_performance"] = categories
    plot_category_performance(categories, OUTPUT_DIR)

    payments = run_payment_analysis(conn)
    results["payment_methods"] = payments
    plot_payment_methods(payments, OUTPUT_DIR)

    countries = run_country_distribution(conn)
    results["country_distribution"] = countries
    plot_country_distribution(countries, OUTPUT_DIR)

    cohorts = run_cohort_analysis(conn)
    results["cohort_retention"] = cohorts
    plot_cohort_retention(cohorts, OUTPUT_DIR)

    rfm = run_rfm_analysis(conn)
    results["rfm_segments"] = rfm
    plot_rfm_segments(rfm, OUTPUT_DIR)

    conn.close()

    with open(OUTPUT_DIR / "results.json", "w") as f:
        serializable = {}
        for k, v in results.items():
            if v:
                serializable[k] = v
        json.dump(serializable, f, indent=2, default=str)

    html = _build_html_report(results)
    report_path = REPORTS_DIR / "data_analysis_report.html"
    with open(report_path, "w") as f:
        f.write(html)

    print(f"\nReport generated: {report_path}")
    print(f"Charts: {OUTPUT_DIR}")


def _build_html_report(results: dict) -> str:
    summary = {}
    if "revenue_trends" in results:
        rev = results["revenue_trends"]
        summary["total_revenue"] = sum(r["revenue"] for r in rev if r.get("revenue"))
    if "covid_top_countries" in results:
        summary["countries_analyzed"] = len(results["covid_top_countries"])
    if "rfm_segments" in results:
        summary["customer_segments"] = len(results["rfm_segments"])
    if "category_performance" in results:
        cats = results["category_performance"]
        summary["top_category"] = max(cats, key=lambda x: x["revenue"])["category"] if cats else "N/A"

    chart_files = sorted(OUTPUT_DIR.glob("*.html"))

    charts_html = ""
    for cf in chart_files:
        rel = cf.relative_to(OUTPUT_DIR.parent)
        charts_html += f'<div class="chart"><h3>{cf.stem.replace("_", " ").title()}</h3><iframe src="{rel}" width="100%" height="500" frameborder="0"></iframe></div>\n'

    summary_items = "".join(
        f'<div class="stat"><span class="stat-label">{k.replace("_", " ").title()}</span><span class="stat-value">{v}</span></div>\n'
        for k, v in summary.items()
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Data Analysis Report</title>
<style>
    body {{ font-family: 'Liberation Serif', Georgia, serif; margin: 0; padding: 20px; background: #f8f9fa; color: #333; }}
    .container {{ max-width: 1200px; margin: 0 auto; background: #fff; padding: 40px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
    h1 {{ color: #000; border-bottom: 2px solid #333; padding-bottom: 10px; }}
    h2 {{ color: #222; margin-top: 40px; }}
    .summary {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }}
    .stat {{ background: #f0f0f0; padding: 15px; border-radius: 6px; text-align: center; }}
    .stat-label {{ display: block; font-size: 12px; text-transform: uppercase; color: #666; }}
    .stat-value {{ display: block; font-size: 24px; font-weight: bold; color: #000; margin-top: 5px; }}
    .chart {{ margin: 30px 0; padding: 20px; background: #fafafa; border-radius: 6px; border: 1px solid #e0e0e0; }}
    .chart h3 {{ margin-top: 0; color: #444; font-size: 16px; }}
    iframe {{ border: none; }}
    .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; text-align: center; color: #888; font-size: 12px; }}
</style>
</head>
<body>
<div class="container">
    <h1>Data Analysis Report</h1>
    <p>Generated: July 2026 | Data Analysis Portfolio</p>

    <h2>Summary</h2>
    <div class="summary">{summary_items}</div>

    <h2>Charts & Visualizations</h2>
    {charts_html}

    <div class="footer">
        <p>Data sources: Our World in Data (COVID-19), simulated business data</p>
        <p>Built with Python, SQLite, SQL, Plotly, Pandas</p>
    </div>
</div>
</body>
</html>"""


def cmd_query(args):
    conn = get_connection()
    print(f"Connected to {DB_PATH}")
    print("Enter SQL queries (empty line to exit):")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            break
        try:
            cursor = conn.execute(line)
            rows = cursor.fetchall()
            if rows:
                for row in rows:
                    print(dict(row))
            else:
                print("(no results)")
        except Exception as e:
            print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Data Analysis Portfolio — SQL + Python + Bash pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m src.main seed          # Download COVID data + generate business data
  python -m src.main analyze all   # Run all analyses and generate charts
  python -m src.main analyze covid # Run only COVID analysis
  python -m src.main analyze sales # Run only sales analysis
  python -m src.main report        # Full analysis + HTML report
  python -m src.main query         # Interactive SQL query mode
        """,
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_dl = sub.add_parser("download", help="Download real COVID-19 dataset")
    p_dl.set_defaults(func=cmd_download)

    p_init = sub.add_parser("initdb", help="Initialize database schema")
    p_init.set_defaults(func=cmd_initdb)

    p_seed = sub.add_parser("seed", help="Download data + seed database")
    p_seed.set_defaults(func=cmd_seed)

    p_an = sub.add_parser("analyze", help="Run analysis (covid, sales, customers, or all)")
    p_an.add_argument("analysis", nargs="?", default="all",
                       choices=["covid", "sales", "customers", "all"])
    p_an.set_defaults(func=cmd_analyze)

    p_rp = sub.add_parser("report", help="Generate full HTML report")
    p_rp.set_defaults(func=cmd_report)

    p_q = sub.add_parser("query", help="Interactive SQL query mode")
    p_q.set_defaults(func=cmd_query)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
