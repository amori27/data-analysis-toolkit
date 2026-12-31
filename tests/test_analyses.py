import pytest

from src.database.connection import get_connection
from src.database.queries import (
    CATEGORY_PERFORMANCE,
    COVID_GDP_CORRELATION,
    COVID_MONTHLY_TRENDS,
    COVID_TOP_COUNTRIES,
    PAYMENT_METHOD_ANALYSIS,
    RFM_ANALYSIS,
    SALES_REVENUE_TRENDS,
    TOP_PRODUCTS,
)
from src.database.schema import FULL_SCHEMA


@pytest.fixture
def db():
    conn = get_connection(":memory:")
    conn.executescript(FULL_SCHEMA)
    conn.commit()

    conn.execute("INSERT INTO products VALUES (1, 'Widget', 'Goods', 'Tools', 10.0, 5.0, 'Sup', 1)")
    conn.execute("INSERT INTO products VALUES (2, 'Gadget', 'Goods', 'Electronics', 25.0, 12.0, 'Sup', 1)")
    conn.execute("INSERT INTO customers VALUES (1, 'Alice', 'Smith', 'a@b.com', 'US', 'NY', '2024-01-01', 'standard', 1)")
    conn.execute("INSERT INTO customers VALUES (2, 'Bob', 'Jones', 'b@b.com', 'UK', 'London', '2024-02-01', 'premium', 1)")
    conn.execute("INSERT INTO customers VALUES (3, 'Charlie', 'Brown', 'c@b.com', 'US', 'LA', '2024-03-01', 'vip', 1)")
    conn.execute("INSERT INTO sales VALUES (1, 1, 1, 2, 10.0, 20.0, '2024-06-15', 'Card', 'US')")
    conn.execute("INSERT INTO sales VALUES (2, 1, 2, 1, 25.0, 25.0, '2024-07-15', 'Card', 'US')")
    conn.execute("INSERT INTO sales VALUES (3, 2, 1, 5, 10.0, 50.0, '2024-06-20', 'PayPal', 'UK')")
    conn.execute("INSERT INTO sales VALUES (4, 3, 2, 3, 25.0, 75.0, '2024-08-01', 'Bank', 'US')")
    conn.execute("INSERT INTO sales VALUES (5, 3, 1, 1, 10.0, 10.0, '2024-08-15', 'Card', 'US')")
    conn.commit()

    yield conn
    conn.close()


def test_revenue_trends_query(db):
    rows = db.execute(SALES_REVENUE_TRENDS).fetchall()
    assert len(rows) > 0
    first = rows[0]
    columns = first.keys()
    assert "month" in columns
    assert "revenue" in columns


def test_top_products_query(db):
    rows = db.execute(TOP_PRODUCTS).fetchall()
    assert len(rows) == 2
    assert rows[0]["product_name"] == "Gadget" or rows[1]["product_name"] == "Gadget"


def test_category_performance_query(db):
    rows = db.execute(CATEGORY_PERFORMANCE).fetchall()
    assert len(rows) == 1
    assert rows[0]["category"] == "Goods"


def test_payment_analysis_query(db):
    rows = db.execute(PAYMENT_METHOD_ANALYSIS).fetchall()
    assert len(rows) >= 2
    total_pct = sum(r["pct_of_revenue"] for r in rows)
    assert abs(total_pct - 100.0) < 1.0


def test_rfm_segmentation(db):
    rows = db.execute(RFM_ANALYSIS).fetchall()
    assert len(rows) > 0
    assert all(r["rfm_segment"] for r in rows)
    total_customers = sum(r["customer_count"] for r in rows)
    assert total_customers == 3


def test_covid_empty_db(db):
    rows = db.execute(COVID_MONTHLY_TRENDS).fetchall()
    assert len(rows) == 0
    rows = db.execute(COVID_TOP_COUNTRIES).fetchall()
    assert len(rows) == 0
    rows = db.execute(COVID_GDP_CORRELATION).fetchall()
    assert len(rows) == 0
