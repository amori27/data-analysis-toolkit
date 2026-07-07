COVID_SCHEMA = """
CREATE TABLE IF NOT EXISTS covid_data (
    iso_code TEXT,
    continent TEXT,
    location TEXT,
    date TEXT,
    total_cases REAL,
    new_cases REAL,
    total_deaths REAL,
    new_deaths REAL,
    reproduction_rate REAL,
    icu_patients REAL,
    hosp_patients REAL,
    total_tests REAL,
    new_tests REAL,
    total_vaccinations REAL,
    people_vaccinated REAL,
    people_fully_vaccinated REAL,
    total_boosters REAL,
    population REAL,
    population_density REAL,
    median_age REAL,
    aged_65_older REAL,
    gdp_per_capita REAL,
    extreme_poverty REAL,
    cardiovasc_death_rate REAL,
    diabetes_prevalence REAL,
    human_development_index REAL,
    excess_mortality_cumulative_absolute REAL,
    excess_mortality_cumulative_per_million REAL
);
"""

PRODUCTS_SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    subcategory TEXT,
    unit_price REAL NOT NULL,
    unit_cost REAL NOT NULL,
    supplier TEXT,
    is_active INTEGER DEFAULT 1
);
"""

CUSTOMERS_SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    customer_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT,
    country TEXT,
    city TEXT,
    signup_date TEXT NOT NULL,
    segment TEXT DEFAULT 'standard',
    is_active INTEGER DEFAULT 1
);
"""

SALES_SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    sale_id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    total_amount REAL NOT NULL,
    sale_date TEXT NOT NULL,
    payment_method TEXT,
    region TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);
"""

INDEXES = """
CREATE INDEX IF NOT EXISTS idx_sales_date ON sales(sale_date);
CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id);
CREATE INDEX IF NOT EXISTS idx_sales_product ON sales(product_id);
CREATE INDEX IF NOT EXISTS idx_covid_location ON covid_data(location);
CREATE INDEX IF NOT EXISTS idx_covid_date ON covid_data(date);
CREATE INDEX IF NOT EXISTS idx_customers_segment ON customers(segment);
CREATE INDEX IF NOT EXISTS idx_customers_country ON customers(country);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
"""

FULL_SCHEMA = COVID_SCHEMA + PRODUCTS_SCHEMA + CUSTOMERS_SCHEMA + SALES_SCHEMA + INDEXES
