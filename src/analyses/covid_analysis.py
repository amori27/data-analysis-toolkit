import logging

from src.database.connection import execute_query
from src.database.queries import (
    COVID_GDP_CORRELATION,
    COVID_MONTHLY_TRENDS,
    COVID_TOP_COUNTRIES,
)

logger = logging.getLogger(__name__)


def run_monthly_trends(conn) -> list[dict]:
    logger.info("Running COVID monthly trends analysis...")
    rows = execute_query(conn, COVID_MONTHLY_TRENDS)
    result = [{
        "location": r["location"],
        "month": r["month"],
        "monthly_cases": r["monthly_cases"],
        "monthly_deaths": r["monthly_deaths"],
        "cases_moving_avg_3m": r["cases_moving_avg_3m"],
        "cfr_pct": r["cfr_pct"],
        "vaccination_pct": r["vaccination_pct"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} monthly trend records")
    return result


def run_top_countries(conn) -> list[dict]:
    logger.info("Running top countries analysis...")
    rows = execute_query(conn, COVID_TOP_COUNTRIES)
    result = [{
        "location": r["location"],
        "population": r["population"],
        "total_cases": r["total_cases"],
        "cases_per_100k": r["cases_per_100k"],
        "total_deaths": r["total_deaths"],
        "deaths_per_100k": r["deaths_per_100k"],
        "cfr_pct": r["cfr_pct"],
        "vaccination_rate": r["vaccination_rate"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} country records")
    return result


def run_gdp_correlation(conn) -> list[dict]:
    logger.info("Running GDP correlation analysis...")
    rows = execute_query(conn, COVID_GDP_CORRELATION)
    result = [{
        "location": r["location"],
        "continent": r["continent"],
        "gdp_per_capita": r["gdp_per_capita"],
        "cfr_pct": r["cfr_pct"],
        "vaccination_pct": r["vaccination_pct"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} GDP correlation records")
    return result
