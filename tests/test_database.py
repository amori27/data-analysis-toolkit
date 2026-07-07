import pytest
import tempfile
from pathlib import Path

from src.database.connection import get_connection
from src.database.schema import FULL_SCHEMA


@pytest.fixture
def db():
    conn = get_connection(":memory:")
    conn.executescript(FULL_SCHEMA)
    conn.commit()
    yield conn
    conn.close()


def test_schema_creation(db):
    tables = db.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    ).fetchall()
    table_names = [r["name"] for r in tables]
    assert "covid_data" in table_names
    assert "products" in table_names
    assert "customers" in table_names
    assert "sales" in table_names


def test_product_insert(db):
    db.execute(
        "INSERT INTO products VALUES (1, 'Test Product', 'Electronics', 'Laptops', 999.99, 499.99, 'TestSupplier', 1)"
    )
    db.commit()
    row = db.execute("SELECT * FROM products WHERE product_id = 1").fetchone()
    assert row["product_name"] == "Test Product"
    assert row["unit_price"] == 999.99


def test_customer_insert(db):
    db.execute(
        "INSERT INTO customers VALUES (1, 'John', 'Doe', 'john@test.com', 'US', 'NYC', '2024-01-01', 'standard', 1)"
    )
    db.commit()
    row = db.execute("SELECT * FROM customers WHERE customer_id = 1").fetchone()
    assert row["first_name"] == "John"
    assert row["segment"] == "standard"


def test_sales_foreign_key(db):
    with pytest.raises(Exception):
        db.execute("INSERT INTO sales (sale_id, customer_id, product_id) VALUES (1, 999, 999)")
        db.commit()


def test_indexes(db):
    indexes = db.execute(
        "SELECT name FROM sqlite_master WHERE type='index'"
    ).fetchall()
    index_names = [r["name"] for r in indexes]
    assert "idx_sales_date" in index_names
    assert "idx_sales_customer" in index_names
    assert "idx_covid_location" in index_names
    assert "idx_customers_segment" in index_names


def test_complex_query(db):
    db.execute("INSERT INTO products VALUES (1, 'Widget', 'Goods', 'Tools', 10.0, 5.0, 'Sup', 1)")
    db.execute("INSERT INTO customers VALUES (1, 'Alice', 'Smith', 'a@b.com', 'US', 'NY', '2024-01-01', 'standard', 1)")
    db.execute("INSERT INTO sales VALUES (1, 1, 1, 2, 10.0, 20.0, '2024-06-15', 'Card', 'US')")
    db.execute("INSERT INTO sales VALUES (2, 1, 1, 1, 10.0, 10.0, '2024-07-15', 'Card', 'US')")
    db.commit()

    result = db.execute("""
        SELECT c.first_name, COUNT(s.sale_id) AS orders, SUM(s.total_amount) AS total
        FROM customers c
        JOIN sales s ON c.customer_id = s.customer_id
        GROUP BY c.customer_id
    """).fetchone()

    assert result["orders"] == 2
    assert result["total"] == 30.0
