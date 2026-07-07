COVID_MONTHLY_TRENDS = """
WITH monthly AS (
    SELECT
        location,
        strftime('%Y-%m', date) AS month,
        SUM(new_cases) AS monthly_cases,
        SUM(new_deaths) AS monthly_deaths,
        MAX(total_vaccinations) AS vaccinations,
        MAX(population) AS population
    FROM covid_data
    WHERE location IS NOT NULL AND new_cases IS NOT NULL
    GROUP BY location, month
),
ranked AS (
    SELECT
        location,
        month,
        monthly_cases,
        monthly_deaths,
        ROUND(AVG(monthly_cases) OVER (
            PARTITION BY location
            ORDER BY month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 2) AS cases_moving_avg_3m,
        ROUND(CAST(monthly_deaths AS REAL) / NULLIF(monthly_cases, 0) * 100, 2) AS cfr_pct,
        ROUND(CAST(vaccinations AS REAL) / NULLIF(population, 0) * 100, 2) AS vaccination_pct
    FROM monthly
    WHERE monthly_cases > 0
)
SELECT * FROM ranked
WHERE location IN ('United States', 'United Kingdom', 'Germany', 'Japan', 'Brazil', 'India', 'South Africa', 'Australia')
ORDER BY location, month;
"""

COVID_TOP_COUNTRIES = """
WITH totals AS (
    SELECT
        location,
        population,
        MAX(total_cases) AS total_cases,
        MAX(total_deaths) AS total_deaths,
        MAX(total_vaccinations) AS total_vaccinations
    FROM covid_data
    WHERE continent IS NOT NULL AND population > 1000000
    GROUP BY location
)
SELECT
    location,
    population,
    total_cases,
    ROUND(CAST(total_cases AS REAL) / population * 100000, 0) AS cases_per_100k,
    total_deaths,
    ROUND(CAST(total_deaths AS REAL) / population * 100000, 0) AS deaths_per_100k,
    ROUND(CAST(total_deaths AS REAL) / NULLIF(total_cases, 0) * 100, 2) AS cfr_pct,
    ROUND(CAST(total_vaccinations AS REAL) / NULLIF(population, 0) * 100, 2) AS vaccination_rate
FROM totals
WHERE total_cases > 0
ORDER BY cases_per_100k DESC
LIMIT 20;
"""

COVID_GDP_CORRELATION = """
SELECT
    c.location,
    c.continent,
    c.gdp_per_capita,
    c.population,
    MAX(c.total_cases) AS total_cases,
    MAX(c.total_deaths) AS total_deaths,
    MAX(c.people_fully_vaccinated) AS fully_vaccinated,
    ROUND(CAST(MAX(c.total_deaths) AS REAL) / NULLIF(MAX(c.total_cases), 0) * 100, 2) AS cfr_pct,
    ROUND(CAST(MAX(c.people_fully_vaccinated) AS REAL) / NULLIF(c.population, 0) * 100, 2) AS vaccination_pct
FROM covid_data c
WHERE c.continent IS NOT NULL AND c.gdp_per_capita IS NOT NULL AND c.population > 0
GROUP BY c.location
HAVING total_cases > 10000
ORDER BY c.gdp_per_capita;
"""

SALES_REVENUE_TRENDS = """
WITH monthly_revenue AS (
    SELECT
        strftime('%Y-%m', sale_date) AS month,
        SUM(total_amount) AS revenue,
        COUNT(DISTINCT customer_id) AS active_customers,
        COUNT(*) AS order_count,
        SUM(quantity) AS units_sold
    FROM sales
    GROUP BY month
),
with_growth AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (ORDER BY month) AS prev_month_revenue,
        active_customers,
        order_count,
        units_sold,
        ROUND(CAST(revenue - LAG(revenue) OVER (ORDER BY month) AS REAL) / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) * 100, 2) AS mom_growth_pct
    FROM monthly_revenue
)
SELECT * FROM with_growth
ORDER BY month;
"""

TOP_PRODUCTS = """
WITH product_sales AS (
    SELECT
        p.product_id,
        p.product_name,
        p.category,
        p.subcategory,
        COUNT(DISTINCT s.customer_id) AS unique_customers,
        SUM(s.quantity) AS total_units_sold,
        SUM(s.total_amount) AS total_revenue,
        SUM(s.quantity * p.unit_cost) AS total_cost,
        ROUND(AVG(s.quantity), 2) AS avg_units_per_order,
        RANK() OVER (ORDER BY SUM(s.total_amount) DESC) AS revenue_rank
    FROM products p
    JOIN sales s ON p.product_id = s.product_id
    GROUP BY p.product_id
)
SELECT *,
    ROUND(total_revenue - total_cost, 2) AS gross_profit,
    ROUND((total_revenue - total_cost) / NULLIF(total_revenue, 0) * 100, 2) AS margin_pct
FROM product_sales
ORDER BY revenue_rank
LIMIT 20;
"""

CUSTOMER_LIFETIME_VALUE = """
WITH customer_metrics AS (
    SELECT
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.country,
        c.segment,
        COUNT(DISTINCT s.sale_id) AS order_count,
        SUM(s.total_amount) AS total_spent,
        ROUND(AVG(s.total_amount), 2) AS avg_order_value,
        ROUND(JULIANDAY(MAX(s.sale_date)) - JULIANDAY(MIN(s.sale_date)), 0) AS days_as_customer,
        ROUND(SUM(s.total_amount) / NULLIF((JULIANDAY(MAX(s.sale_date)) - JULIANDAY(MIN(s.sale_date))) / 30.0, 0), 2) AS monthly_value
    FROM customers c
    JOIN sales s ON c.customer_id = s.customer_id
    GROUP BY c.customer_id
),
segmented AS (
    SELECT *,
        CASE
            WHEN total_spent >= NTILE(4) OVER (ORDER BY total_spent DESC) THEN 'Platinum'
            WHEN total_spent >= NTILE(4) OVER (ORDER BY total_spent DESC) THEN 'Gold'
            WHEN total_spent >= NTILE(4) OVER (ORDER BY total_spent DESC) THEN 'Silver'
            ELSE 'Bronze'
        END AS value_tier,
        RANK() OVER (ORDER BY total_spent DESC) AS value_rank
    FROM customer_metrics
)
SELECT * FROM segmented
ORDER BY value_rank
LIMIT 20;
"""

PAYMENT_METHOD_ANALYSIS = """
SELECT
    payment_method,
    COUNT(*) AS transaction_count,
    SUM(total_amount) AS total_revenue,
    ROUND(AVG(total_amount), 2) AS avg_transaction_value,
    ROUND(CAST(COUNT(*) AS REAL) / SUM(COUNT(*)) OVER () * 100, 2) AS pct_of_transactions,
    ROUND(CAST(SUM(total_amount) AS REAL) / SUM(SUM(total_amount)) OVER () * 100, 2) AS pct_of_revenue
FROM sales
GROUP BY payment_method
ORDER BY total_revenue DESC;
"""

COHORT_ANALYSIS = """
WITH cohort AS (
    SELECT
        customer_id,
        strftime('%Y-%m', MIN(sale_date)) AS cohort_month,
        strftime('%Y-%m', sale_date) AS activity_month,
        ROUND((JULIANDAY(sale_date) - JULIANDAY(MIN(sale_date) OVER (PARTITION BY customer_id))) / 30) AS period
    FROM sales
    GROUP BY customer_id, activity_month
),
cohort_sizes AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS size
    FROM cohort
    GROUP BY cohort_month
),
cohort_retention AS (
    SELECT
        c.cohort_month,
        c.period,
        COUNT(DISTINCT c.customer_id) AS active_users,
        ROUND(CAST(COUNT(DISTINCT c.customer_id) AS REAL) / NULLIF(cs.size, 0) * 100, 1) AS retention_pct
    FROM cohort c
    JOIN cohort_sizes cs ON c.cohort_month = cs.cohort_month
    GROUP BY c.cohort_month, c.period
)
SELECT * FROM cohort_retention
WHERE cohort_month >= (SELECT MIN(cohort_month) FROM cohort)
ORDER BY cohort_month, period;
"""

RFM_ANALYSIS = """
WITH rfm AS (
    SELECT
        c.customer_id,
        c.first_name || ' ' || c.last_name AS customer_name,
        c.country,
        c.segment,
        ROUND(JULIANDAY('2026-07-07') - JULIANDAY(MAX(s.sale_date)), 0) AS recency,
        COUNT(DISTINCT s.sale_id) AS frequency,
        SUM(s.total_amount) AS monetary
    FROM customers c
    JOIN sales s ON c.customer_id = s.customer_id
    WHERE s.sale_date IS NOT NULL
    GROUP BY c.customer_id
),
rfm_scores AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency DESC) AS recency_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS monetary_score
    FROM rfm
),
rfm_segments AS (
    SELECT *,
        recency_score || frequency_score || monetary_score AS rfm_cell,
        CASE
            WHEN recency_score >= 4 AND frequency_score >= 4 THEN 'Champions'
            WHEN recency_score >= 4 AND frequency_score >= 2 THEN 'Loyal Customers'
            WHEN recency_score >= 3 AND frequency_score >= 3 THEN 'Potential Loyalists'
            WHEN recency_score >= 4 AND frequency_score <= 1 THEN 'New Customers'
            WHEN recency_score <= 2 AND frequency_score >= 4 THEN 'At Risk'
            WHEN recency_score <= 2 AND frequency_score >= 2 THEN 'Needs Attention'
            WHEN recency_score <= 1 AND frequency_score <= 1 THEN 'Lost'
            ELSE 'Others'
        END AS rfm_segment
    FROM rfm_scores
)
SELECT
    rfm_segment,
    COUNT(*) AS customer_count,
    ROUND(AVG(monetary), 2) AS avg_monetary,
    ROUND(AVG(frequency), 1) AS avg_frequency,
    ROUND(AVG(recency), 1) AS avg_recency
FROM rfm_segments
GROUP BY rfm_segment
ORDER BY customer_count DESC;
"""

CATEGORY_PERFORMANCE = """
SELECT
    p.category,
    COUNT(DISTINCT s.sale_id) AS order_count,
    SUM(s.quantity) AS units_sold,
    SUM(s.total_amount) AS revenue,
    ROUND(SUM(s.total_amount) - SUM(s.quantity * p.unit_cost), 2) AS profit,
    ROUND((SUM(s.total_amount) - SUM(s.quantity * p.unit_cost)) / NULLIF(SUM(s.total_amount), 0) * 100, 2) AS margin_pct,
    ROUND(AVG(s.quantity), 2) AS avg_units_per_order,
    ROUND(AVG(s.total_amount), 2) AS avg_order_value
FROM products p
JOIN sales s ON p.product_id = s.product_id
GROUP BY p.category
ORDER BY revenue DESC;
"""

COUNTRY_DISTRIBUTION = """
SELECT
    c.country,
    COUNT(DISTINCT c.customer_id) AS customer_count,
    COUNT(s.sale_id) AS order_count,
    SUM(s.total_amount) AS total_revenue,
    ROUND(AVG(s.total_amount), 2) AS avg_order_value,
    ROUND(SUM(s.total_amount) / NULLIF(COUNT(DISTINCT c.customer_id), 0), 2) AS revenue_per_customer
FROM customers c
JOIN sales s ON c.customer_id = s.customer_id
GROUP BY c.country
ORDER BY total_revenue DESC;
"""
