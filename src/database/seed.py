import csv
import logging
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from src.database.connection import execute_script
from src.database.schema import FULL_SCHEMA

logger = logging.getLogger(__name__)

random.seed(42)


def download_covid_data(data_dir: Path) -> Path | None:
    import urllib.request
    url = "https://covid.ourworldindata.org/data/owid-covid-data.csv"
    dest = data_dir / "raw" / "owid-covid-data.csv"
    dest.parent.mkdir(parents=True, exist_ok=True)

    if dest.exists() and dest.stat().st_size > 100000:
        logger.info(f"COVID data already exists at {dest}")
        return dest

    try:
        logger.info(f"Downloading COVID data from {url}...")
        urllib.request.urlretrieve(url, dest)
        logger.info(f"Downloaded to {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
        return dest
    except (OSError, ValueError) as e:
        logger.warning(f"Could not download COVID data: {e}")
        logger.info("Continuing with generated business data only")
        return None


def load_covid_data(conn, csv_path: Path | None, chunk_size: int = 5000):
    if csv_path is None or not csv_path.exists():
        logger.info("No COVID data to load")
        return

    if csv_path.suffix.lower() == ".parquet":
        return load_parquet_data(conn, csv_path, chunk_size)

    cursor = conn.cursor()
    total = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = list(reader.fieldnames or [])
        placeholders = ",".join(["?"] * len(cols))
        insert_sql = f"INSERT OR IGNORE INTO covid_data ({','.join(cols)}) VALUES ({placeholders})"

        batch = []
        for row in reader:
            vals: list[float | str | None] = []
            for c in cols:
                v = row.get(c, "")
                if v == "":
                    vals.append(None)
                else:
                    try:
                        vals.append(float(v))
                    except ValueError:
                        vals.append(v)
            batch.append(vals)
            total += 1

            if len(batch) >= chunk_size:
                cursor.executemany(insert_sql, batch)
                conn.commit()
                batch = []

        if batch:
            cursor.executemany(insert_sql, batch)
            conn.commit()

    logger.info(f"Loaded {total} COVID data rows")


def load_parquet_data(conn, parquet_path: Path | None, chunk_size: int = 5000):
    if parquet_path is None or not parquet_path.exists():
        logger.info("No Parquet data to load")
        return

    import pandas as pd
    cursor = conn.cursor()
    total = 0

    df = pd.read_parquet(parquet_path)
    cols = list(df.columns)
    placeholders = ",".join(["?"] * len(cols))
    insert_sql = f"INSERT OR IGNORE INTO covid_data ({','.join(cols)}) VALUES ({placeholders})"

    for start in range(0, len(df), chunk_size):
        chunk = df.iloc[start : start + chunk_size]
        batch = []
        for _, row in chunk.iterrows():
            vals: list[float | str | None] = []
            for c in cols:
                v = row[c]
                if pd.isna(v):
                    vals.append(None)
                else:
                    vals.append(v.item() if hasattr(v, "item") else v)
            batch.append(vals)
        cursor.executemany(insert_sql, batch)
        conn.commit()
        total += len(batch)

    logger.info(f"Loaded {total} Parquet data rows")


def _generate_products() -> list[dict]:
    categories: dict[str, dict[str, Any]] = {
        "Electronics": {
            "subcategories": ["Laptops", "Smartphones", "Accessories", "Audio", "Cameras"],
            "price_range": (15.99, 2499.99),
            "suppliers": ["TechGlobal", "ElectroWorld", "GigaSupply", "NanoTech"],
        },
        "Clothing": {
            "subcategories": ["Shirts", "Pants", "Jackets", "Shoes", "Accessories"],
            "price_range": (9.99, 299.99),
            "suppliers": ["FashionHub", "StyleDirect", "GarmentPro", "TextileCorp"],
        },
        "Home & Garden": {
            "subcategories": ["Furniture", "Decor", "Kitchen", "Garden", "Lighting"],
            "price_range": (4.99, 899.99),
            "suppliers": ["HomeBase", "GardenPlus", "InteriorCraft", "DomesticSupply"],
        },
        "Sports": {
            "subcategories": ["Fitness", "Outdoor", "Team Sports", "Swimming", "Cycling"],
            "price_range": (5.99, 599.99),
            "suppliers": ["SportMax", "ActiveGear", "FitSupply", "OutdoorPro"],
        },
        "Books": {
            "subcategories": ["Fiction", "Non-Fiction", "Technical", "Children", "Academic"],
            "price_range": (7.99, 149.99),
            "suppliers": ["BookWorld", "PageTurner", "KnowledgePress", "AcademicBooks"],
        },
        "Food & Beverages": {
            "subcategories": ["Beverages", "Snacks", "Organic", "Imported", "Bulk"],
            "price_range": (1.99, 89.99),
            "suppliers": ["FreshDirect", "FoodSupply", "OrganicFarm", "GlobalFoods"],
        },
    }

    products = []
    pid = 1
    adjectives = ["Premium", "Essential", "Pro", "Classic", "Ultra", "Compact", "Deluxe", "Eco", "Smart", "Advanced"]
    nouns = ["Pack", "Kit", "Set", "Bundle", "Collection", "Series", "Edition", "Model", "System", "Solution"]

    for category, info in categories.items():
        for subcategory in info["subcategories"]:
            for _ in range(random.randint(3, 6)):
                low, high = info["price_range"]
                price = round(random.uniform(low, high), 2)
                cost = round(price * random.uniform(0.35, 0.65), 2)
                adj = random.choice(adjectives)
                noun = random.choice(nouns)
                name = f"{adj} {subcategory} {noun}"

                products.append({
                    "product_id": pid,
                    "product_name": name,
                    "category": category,
                    "subcategory": subcategory,
                    "unit_price": price,
                    "unit_cost": cost,
                    "supplier": random.choice(info["suppliers"]),
                    "is_active": 1 if random.random() > 0.1 else 0,
                })
                pid += 1
    return products


def _generate_customers(count: int = 500) -> list[dict]:
    countries = {
        "United States": ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"],
        "United Kingdom": ["London", "Manchester", "Birmingham", "Liverpool", "Edinburgh"],
        "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne"],
        "Canada": ["Toronto", "Vancouver", "Montreal", "Calgary", "Ottawa"],
        "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide"],
        "India": ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai"],
        "UAE": ["Dubai", "Abu Dhabi", "Sharjah"],
        "Japan": ["Tokyo", "Osaka", "Kyoto", "Yokohama"],
        "France": ["Paris", "Lyon", "Marseille", "Toulouse"],
        "Brazil": ["Sao Paulo", "Rio de Janeiro", "Brasilia"],
    }

    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", "David", "Elizabeth",
                   "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah", "Christopher", "Karen",
                   "Daniel", "Lisa", "Matthew", "Nancy", "Anthony", "Margaret", "Mark", "Betty", "Donald", "Sandra",
                   "Steven", "Ashley", "Andrew", "Dorothy", "Paul", "Kimberly", "Joshua", "Emily", "Kenneth", "Donna",
                   "Kevin", "Michelle", "Brian", "Carol", "George", "Amanda", "Timothy", "Melissa", "Ronald", "Deborah",
                   "Ahmed", "Fatima", "Mohammed", "Aisha", "Ali", "Zainab", "Hassan", "Noor", "Hussein", "Layla"]

    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
                  "Wilson", "Anderson", "Taylor", "Thomas", "Jackson", "White", "Harris", "Clark", "Lewis", "Walker",
                  "Ali", "Hassan", "Hussein", "Ahmed", "Khan", "Patel", "Singh", "Kumar", "Chen", "Wang",
                  "Kim", "Lee", "Park", "Chang", "Yamamoto", "Tanaka", "Sato", "Ito", "Watanabe", "Nakamura"]

    segments = ["standard", "premium", "enterprise", "vip"]

    customers = []
    for cid in range(1, count + 1):
        country = random.choice(list(countries.keys()))
        city = random.choice(countries[country])
        first = random.choice(first_names)
        last = random.choice(last_names)
        signup = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 900))
        segment = random.choices(segments, weights=[60, 25, 10, 5])[0]
        email = f"{first.lower()}.{last.lower()}{random.randint(1, 999)}@example.com"

        customers.append({
            "customer_id": cid,
            "first_name": first,
            "last_name": last,
            "email": email,
            "country": country,
            "city": city,
            "signup_date": signup.strftime("%Y-%m-%d"),
            "segment": segment,
            "is_active": 1 if random.random() > 0.15 else 0,
        })
    return customers


def _generate_sales(products: list[dict], customers: list[dict], count: int = 10000) -> list[dict]:
    payment_methods = ["Credit Card", "PayPal", "Debit Card", "Bank Transfer", "Crypto"]

    active_customers = [c for c in customers if c["is_active"]]
    active_products = [p for p in products if p["is_active"]]

    sales = []
    datetime(2024, 1, 1)

    for sid in range(1, count + 1):
        customer = random.choice(active_customers)
        product = random.choice(active_products)
        qty = random.choices([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], weights=[30, 25, 15, 10, 8, 5, 3, 2, 1, 1])[0]

        price_near_signup = datetime.strptime(customer["signup_date"], "%Y-%m-%d") + timedelta(days=random.randint(1, 900))
        sale_date = min(price_near_signup, datetime(2026, 7, 7))
        if sale_date < datetime(2024, 1, 1):
            sale_date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 900))

        total = round(product["unit_price"] * qty, 2)

        sales.append({
            "sale_id": sid,
            "customer_id": customer["customer_id"],
            "product_id": product["product_id"],
            "quantity": qty,
            "unit_price": product["unit_price"],
            "total_amount": total,
            "sale_date": sale_date.strftime("%Y-%m-%d"),
            "payment_method": random.choice(payment_methods),
            "region": customer["country"],
        })

    sales.sort(key=lambda x: x["sale_date"])
    return sales


def seed_database(conn, data_dir: Path | None = None):
    logger.info("Creating database schema...")
    execute_script(conn, FULL_SCHEMA)

    if data_dir:
        try:
            parquet_path = data_dir / "raw" / "owid-covid-data.parquet"
            csv_path = download_covid_data(data_dir)
            if parquet_path.exists():
                load_parquet_data(conn, parquet_path)
            elif csv_path is not None:
                load_covid_data(conn, csv_path)
        except (OSError, ValueError, sqlite3.Error) as e:
            logger.warning(f"COVID data loading skipped: {e}")

    logger.info("Generating products...")
    products = _generate_products()
    conn.executemany(
        "INSERT OR IGNORE INTO products VALUES (:product_id, :product_name, :category, :subcategory, :unit_price, :unit_cost, :supplier, :is_active)",
        products,
    )
    conn.commit()
    logger.info(f"Inserted {len(products)} products")

    logger.info("Generating customers...")
    customers = _generate_customers(500)
    conn.executemany(
        "INSERT OR IGNORE INTO customers VALUES (:customer_id, :first_name, :last_name, :email, :country, :city, :signup_date, :segment, :is_active)",
        customers,
    )
    conn.commit()
    logger.info(f"Inserted {len(customers)} customers")

    logger.info("Generating sales...")
    sales = _generate_sales(products, customers, 10000)
    conn.executemany(
        "INSERT OR IGNORE INTO sales VALUES (:sale_id, :customer_id, :product_id, :quantity, :unit_price, :total_amount, :sale_date, :payment_method, :region)",
        sales,
    )
    conn.commit()
    logger.info(f"Inserted {len(sales)} sales")
