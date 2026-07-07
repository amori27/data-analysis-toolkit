import logging

from src.database.connection import execute_query
from src.database.queries import (
    SALES_REVENUE_TRENDS,
    TOP_PRODUCTS,
    CATEGORY_PERFORMANCE,
    PAYMENT_METHOD_ANALYSIS,
    COUNTRY_DISTRIBUTION,
    COHORT_ANALYSIS,
)

logger = logging.getLogger(__name__)


def run_revenue_trends(conn) -> list[dict]:
    logger.info("Running revenue trends analysis...")
    rows = execute_query(conn, SALES_REVENUE_TRENDS)
    result = [{
        "month": r["month"],
        "revenue": r["revenue"],
        "prev_month_revenue": r["prev_month_revenue"],
        "mom_growth_pct": r["mom_growth_pct"],
        "active_customers": r["active_customers"],
        "order_count": r["order_count"],
        "units_sold": r["units_sold"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} revenue trend records")
    return result


def run_top_products(conn) -> list[dict]:
    logger.info("Running top products analysis...")
    rows = execute_query(conn, TOP_PRODUCTS)
    result = [{
        "product_name": r["product_name"],
        "category": r["category"],
        "subcategory": r["subcategory"],
        "unique_customers": r["unique_customers"],
        "total_units_sold": r["total_units_sold"],
        "total_revenue": r["total_revenue"],
        "gross_profit": r["gross_profit"],
        "margin_pct": r["margin_pct"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} top product records")
    return result


def run_category_performance(conn) -> list[dict]:
    logger.info("Running category performance analysis...")
    rows = execute_query(conn, CATEGORY_PERFORMANCE)
    result = [{
        "category": r["category"],
        "units_sold": r["units_sold"],
        "revenue": r["revenue"],
        "profit": r["profit"],
        "margin_pct": r["margin_pct"],
        "avg_order_value": r["avg_order_value"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} category records")
    return result


def run_payment_analysis(conn) -> list[dict]:
    logger.info("Running payment method analysis...")
    rows = execute_query(conn, PAYMENT_METHOD_ANALYSIS)
    result = [{
        "payment_method": r["payment_method"],
        "transaction_count": r["transaction_count"],
        "total_revenue": r["total_revenue"],
        "avg_transaction_value": r["avg_transaction_value"],
        "pct_of_transactions": r["pct_of_transactions"],
        "pct_of_revenue": r["pct_of_revenue"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} payment method records")
    return result


def run_country_distribution(conn) -> list[dict]:
    logger.info("Running country distribution analysis...")
    rows = execute_query(conn, COUNTRY_DISTRIBUTION)
    result = [{
        "country": r["country"],
        "customer_count": r["customer_count"],
        "order_count": r["order_count"],
        "total_revenue": r["total_revenue"],
        "avg_order_value": r["avg_order_value"],
        "revenue_per_customer": r["revenue_per_customer"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} country distribution records")
    return result


def run_cohort_analysis(conn) -> list[dict]:
    logger.info("Running cohort retention analysis...")
    rows = execute_query(conn, COHORT_ANALYSIS)
    result = [{
        "cohort_month": r["cohort_month"],
        "period": r["period"],
        "active_users": r["active_users"],
        "retention_pct": r["retention_pct"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} cohort records")
    return result
