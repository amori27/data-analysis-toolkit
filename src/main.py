import argparse
import json
import logging
import sys
from pathlib import Path

from src.database.connection import get_connection, DB_PATH
from src.database.schema import FULL_SCHEMA
from src.database.seed import download_covid_data, load_covid_data, load_parquet_data, seed_database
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

    if hasattr(args, "parquet") and args.parquet:
        parquet_path = Path(args.parquet)
        if parquet_path.exists():
            load_parquet_data(conn, parquet_path)
        else:
            logger.error(f"Parquet file not found: {parquet_path}")
            conn.close()
            return
    else:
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
        summary["total_revenue"] = f"${sum(r['revenue'] for r in rev if r.get('revenue')):,.0f}"
    if "covid_top_countries" in results:
        summary["countries_analyzed"] = str(len(results["covid_top_countries"]))
    if "rfm_segments" in results:
        summary["customer_segments"] = str(len(results["rfm_segments"]))
    if "category_performance" in results:
        cats = results["category_performance"]
        summary["top_category"] = max(cats, key=lambda x: x["revenue"])["category"] if cats else "N/A"
    if "revenue_trends" in results:
        rev = results["revenue_trends"]
        summary["months"] = str(len(rev))
    if "top_products" in results:
        summary["top_products"] = str(len(results["top_products"]))

    chart_files = sorted(OUTPUT_DIR.glob("*.html"))

    sections = {
        "covid": {"label": "COVID-19", "icon": "🦠", "charts": []},
        "sales": {"label": "Sales", "icon": "📊", "charts": []},
        "customers": {"label": "Customers", "icon": "👥", "charts": []},
    }

    charts_nav = ""
    charts_content = ""
    chart_idx = 0

    for cf in chart_files:
        rel = "../" + cf.relative_to(ROOT).as_posix()
        name = cf.stem.replace("_", " ").title()
        stem = cf.stem

        if "covid" in stem:
            key = "covid"
        elif any(x in stem for x in ("revenue", "product", "category", "payment", "country", "cohort")):
            key = "sales"
        elif "rfm" in stem or "clv" in stem:
            key = "customers"
        else:
            key = "sales"

        sections[key]["charts"].append((name, rel))
        active = "active" if chart_idx == 0 else ""
        charts_nav += f'<button class="chart-tab {active}" data-chart="chart-{chart_idx}">{name}</button>\n'
        charts_content += f'<div class="chart-panel {"active" if chart_idx == 0 else ""}" id="chart-{chart_idx}"><iframe src="{rel}" width="100%" height="520" frameborder="0"></iframe></div>\n'
        chart_idx += 1

    summary_cards = ""
    card_icons = {
        "total_revenue": "💰",
        "countries_analyzed": "🌍",
        "customer_segments": "🎯",
        "top_category": "🏆",
        "months": "📅",
        "top_products": "📦",
    }
    for k, v in summary.items():
        icon = card_icons.get(k, "📈")
        label = k.replace("_", " ").title()
        summary_cards += f'<div class="stat-card"><div class="stat-icon">{icon}</div><div class="stat-body"><span class="stat-label">{label}</span><span class="stat-value">{v}</span></div></div>\n'

    section_tabs = ""
    section_panels = ""
    sec_idx = 0
    for key, sec in sections.items():
        if not sec["charts"]:
            continue
        ico = sec["icon"]
        active = "active" if sec_idx == 0 else ""
        section_tabs += f'<button class="section-tab {active}" data-section="{key}">{ico} {sec["label"]}</button>\n'

        panel_charts = ""
        for name, rel in sec["charts"]:
            panel_charts += f'<div class="chart-card"><div class="chart-header"><span class="chart-title">{name}</span></div><div class="chart-body"><iframe src="{rel}" width="100%" height="480" frameborder="0" loading="lazy"></iframe></div></div>\n'

        section_panels += f'<div class="section-panel {"active" if sec_idx == 0 else ""}" id="section-{key}">{panel_charts}</div>\n'
        sec_idx += 1

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Data Analysis Dashboard</title>
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background: #f0f2f5; color: #1a1a2e; line-height: 1.6;
  }}
  .app {{ display: flex; min-height: 100vh; }}
  .sidebar {{
    width: 240px; background: #1a1a2e; color: #fff; padding: 24px 0;
    position: fixed; top: 0; left: 0; height: 100vh; overflow-y: auto;
    z-index: 100;
  }}
  .sidebar-brand {{ padding: 0 20px 24px; border-bottom: 1px solid rgba(255,255,255,0.1); margin-bottom: 16px; }}
  .sidebar-brand h1 {{ font-size: 18px; font-weight: 700; color: #fff; }}
  .sidebar-brand p {{ font-size: 11px; color: rgba(255,255,255,0.5); text-transform: uppercase; letter-spacing: 1px; margin-top: 4px; }}
  .sidebar-nav {{ list-style: none; }}
  .sidebar-nav li {{ padding: 8px 20px; cursor: pointer; font-size: 13px; color: rgba(255,255,255,0.6); transition: all 0.2s; border-left: 3px solid transparent; }}
  .sidebar-nav li:hover {{ color: #fff; background: rgba(255,255,255,0.05); }}
  .sidebar-nav li.active {{ color: #fff; border-left-color: #4fc3f7; background: rgba(79,195,247,0.1); font-weight: 600; }}
  .sidebar-nav li.section-header {{ font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; color: rgba(255,255,255,0.3); padding-top: 16px; cursor: default; border-left: none; }}
  .main {{ flex: 1; margin-left: 240px; padding: 0; }}
  .topbar {{
    background: #fff; padding: 16px 32px; display: flex; align-items: center;
    justify-content: space-between; border-bottom: 1px solid #e8e8e8;
    position: sticky; top: 0; z-index: 50;
  }}
  .topbar-title {{ font-size: 16px; font-weight: 600; color: #1a1a2e; }}
  .topbar-controls {{ display: flex; align-items: center; gap: 12px; }}
  .theme-toggle {{
    background: none; border: 1px solid #ddd; border-radius: 6px; padding: 6px 12px;
    font-size: 13px; cursor: pointer; color: #666; transition: all 0.2s;
  }}
  .theme-toggle:hover {{ border-color: #4fc3f7; color: #4fc3f7; }}
  .content {{ padding: 24px 32px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 32px; }}
  .stat-card {{
    background: #fff; border-radius: 10px; padding: 18px 20px;
    display: flex; align-items: center; gap: 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06); border: 1px solid #eee;
    transition: transform 0.2s, box-shadow 0.2s;
  }}
  .stat-card:hover {{ transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
  .stat-icon {{ font-size: 28px; width: 48px; height: 48px; display: flex; align-items: center; justify-content: center; background: #f0f4f8; border-radius: 10px; }}
  .stat-body {{ flex: 1; }}
  .stat-label {{ display: block; font-size: 11px; text-transform: uppercase; letter-spacing: 0.5px; color: #888; }}
  .stat-value {{ display: block; font-size: 20px; font-weight: 700; color: #1a1a2e; margin-top: 2px; }}
  .section-tabs {{
    display: flex; gap: 4px; margin-bottom: 24px; background: #fff;
    padding: 4px; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    border: 1px solid #eee; overflow-x: auto;
  }}
  .section-tab {{
    flex: 1; padding: 10px 20px; border: none; background: transparent;
    font-size: 13px; font-weight: 500; color: #888; cursor: pointer;
    border-radius: 8px; transition: all 0.2s; white-space: nowrap;
  }}
  .section-tab:hover {{ background: #f5f5f5; color: #555; }}
  .section-tab.active {{ background: #1a1a2e; color: #fff; }}
  .section-panel {{ display: none; }}
  .section-panel.active {{ display: block; }}
  .chart-card {{
    background: #fff; border-radius: 10px; margin-bottom: 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06); border: 1px solid #eee;
    overflow: hidden; transition: box-shadow 0.2s;
  }}
  .chart-card:hover {{ box-shadow: 0 4px 16px rgba(0,0,0,0.1); }}
  .chart-header {{ padding: 14px 20px; border-bottom: 1px solid #f0f0f0; background: #fafafa; }}
  .chart-title {{ font-size: 14px; font-weight: 600; color: #333; }}
  .chart-body {{ padding: 4px; }}
  .chart-body iframe {{ width: 100%; height: 480px; border: none; display: block; }}
  .footer {{ text-align: center; padding: 32px; color: #999; font-size: 12px; border-top: 1px solid #eee; margin-top: 16px; }}
  .dark {{ background: #0f0f23; color: #e0e0e0; }}
  .dark .topbar {{ background: #16163a; border-bottom-color: #2a2a5a; }}
  .dark .topbar-title {{ color: #e0e0e0; }}
  .dark .theme-toggle {{ border-color: #3a3a6a; color: #aaa; }}
  .dark .stat-card {{ background: #16163a; border-color: #2a2a5a; }}
  .dark .stat-value {{ color: #e0e0e0; }}
  .dark .stat-icon {{ background: #1f1f4a; }}
  .dark .section-tabs {{ background: #16163a; border-color: #2a2a5a; }}
  .dark .section-tab {{ color: #888; }}
  .dark .section-tab:hover {{ background: #2a2a5a; color: #ccc; }}
  .dark .section-tab.active {{ background: #4fc3f7; color: #0f0f23; }}
  .dark .chart-card {{ background: #16163a; border-color: #2a2a5a; }}
  .dark .chart-header {{ background: #1a1a40; border-bottom-color: #2a2a5a; }}
  .dark .chart-title {{ color: #ccc; }}
  .dark .footer {{ border-top-color: #2a2a5a; color: #666; }}
  .dark .sidebar {{ background: #0a0a1a; }}
  .dark .sidebar-brand h1 {{ color: #e0e0e0; }}
  .dark .sidebar-brand p {{ color: rgba(255,255,255,0.3); }}
  .dark .sidebar-nav li {{ color: rgba(255,255,255,0.4); }}
  .dark .sidebar-nav li:hover {{ color: #fff; background: rgba(255,255,255,0.05); }}
  .dark .sidebar-nav li.active {{ color: #4fc3f7; border-left-color: #4fc3f7; }}
  @media (max-width: 768px) {{
    .sidebar {{ display: none; }}
    .main {{ margin-left: 0; }}
    .content {{ padding: 16px; }}
    .topbar {{ padding: 12px 16px; }}
    .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
    .section-tabs {{ overflow-x: auto; }}
    .section-tab {{ font-size: 12px; padding: 8px 12px; }}
  }}
</style>
</head>
<body>
<div class="app">
  <nav class="sidebar">
    <div class="sidebar-brand">
      <h1>Data Toolkit</h1>
      <p>Analysis Dashboard</p>
    </div>
    <ul class="sidebar-nav">
      <li class="section-header">Navigation</li>
      {chr(10).join(f'<li class="{"active" if i == 0 else ""}" onclick="document.getElementById(\'section-{k}\').scrollIntoView({{behavior:\'smooth\'}});">{sec["icon"]} {sec["label"]}</li>' for i, (k, sec) in enumerate(sections.items()) if sec["charts"])}
      <li class="section-header">Info</li>
      <li onclick="window.open(\'https://github.com/amori27/data-analysis-toolkit\',\'_blank\')">GitHub Repo</li>
    </ul>
  </nav>
  <div class="main">
    <div class="topbar">
      <span class="topbar-title">Data Analysis Dashboard</span>
      <div class="topbar-controls">
        <button class="theme-toggle" onclick="document.body.classList.toggle('dark')">🌓 Toggle Theme</button>
      </div>
    </div>
    <div class="content">
      <div class="kpi-grid">{summary_cards}</div>
      <div class="section-tabs">{section_tabs}</div>
      {section_panels}
      <div class="footer">
        <p>Data sources: Our World in Data (COVID-19), simulated business data</p>
        <p>Generated with Python, SQLite, SQL, Plotly, Pandas</p>
      </div>
    </div>
  </div>
</div>
<script>
  document.querySelectorAll('.section-tab').forEach(tab => {{
    tab.addEventListener('click', function() {{
      document.querySelectorAll('.section-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.section-panel').forEach(p => p.classList.remove('active'));
      this.classList.add('active');
      document.getElementById('section-' + this.dataset.section).classList.add('active');
    }});
  }});
</script>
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
    p_seed.add_argument("--parquet", "-p", help="Path to a Parquet file to load instead of downloading CSV")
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
