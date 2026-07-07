import logging

from src.database.connection import execute_query
from src.database.queries import (
    CUSTOMER_LIFETIME_VALUE,
    RFM_ANALYSIS,
)

logger = logging.getLogger(__name__)


def run_clv_analysis(conn) -> list[dict]:
    logger.info("Running customer lifetime value analysis...")
    rows = execute_query(conn, CUSTOMER_LIFETIME_VALUE)
    result = [{
        "customer_name": r["customer_name"],
        "country": r["country"],
        "segment": r["segment"],
        "order_count": r["order_count"],
        "total_spent": r["total_spent"],
        "avg_order_value": r["avg_order_value"],
        "monthly_value": r["monthly_value"],
        "days_as_customer": r["days_as_customer"],
        "value_tier": r["value_tier"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} CLV records")
    return result


def run_rfm_analysis(conn) -> list[dict]:
    logger.info("Running RFM segmentation analysis...")
    rows = execute_query(conn, RFM_ANALYSIS)
    result = [{
        "rfm_segment": r["rfm_segment"],
        "customer_count": r["customer_count"],
        "avg_monetary": r["avg_monetary"],
        "avg_frequency": r["avg_frequency"],
        "avg_recency": r["avg_recency"],
    } for r in rows]
    logger.info(f"  Retrieved {len(result)} RFM segment records")
    return result
