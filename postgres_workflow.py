import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text

# ---- EDIT THESE 5 VALUES ----
DB_USER = "postgres"
DB_PASS = "Dharmasai*25"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "Exam_db"
# ----------------------------

DATA_DIR = Path("Data")
OUT_DIR = Path("output_postgres")
OUT_DIR.mkdir(exist_ok=True)

def get_engine():
    url = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(url)

def load_csvs_to_postgres(engine):
    # Read CSVs
    fact_sales   = pd.read_csv(DATA_DIR / "fact_sales.csv")
    dim_date     = pd.read_csv(DATA_DIR / "dim_date.csv")
    dim_store    = pd.read_csv(DATA_DIR / "dim_store.csv")
    dim_product  = pd.read_csv(DATA_DIR / "dim_product.csv")
    dim_customer = pd.read_csv(DATA_DIR / "dim_customer.csv")
    orders       = pd.read_csv(DATA_DIR / "orders.csv")

    # Load into Postgres (creates tables)
    fact_sales.to_sql("fact_sales", engine, if_exists="replace", index=False)
    dim_date.to_sql("dim_date", engine, if_exists="replace", index=False)
    dim_store.to_sql("dim_store", engine, if_exists="replace", index=False)
    dim_product.to_sql("dim_product", engine, if_exists="replace", index=False)
    dim_customer.to_sql("dim_customer", engine, if_exists="replace", index=False)
    orders.to_sql("orders", engine, if_exists="replace", index=False)

    print("✅ Loaded CSVs into PostgreSQL (tables created/replaced).")

def run_queries(engine):
    # Q1
    q1 = """
    SELECT
        s.region,
        p.category,
        SUM(f.total_amount) AS total_sales
    FROM fact_sales f
    JOIN dim_store s ON f.store_key = s.store_key
    JOIN dim_product p ON f.product_key = p.product_key
    GROUP BY s.region, p.category
    ORDER BY s.region, total_sales DESC;
    """

    # Q2
    q2 = """
    WITH store_sales AS (
        SELECT
            s.region,
            s.store_key,
            s.store_name,
            SUM(f.total_amount) AS store_sales
        FROM fact_sales f
        JOIN dim_store s ON f.store_key = s.store_key
        GROUP BY s.region, s.store_key, s.store_name
    ),
    region_total AS (
        SELECT region, SUM(store_sales) AS region_sales
        FROM store_sales
        GROUP BY region
    ),
    contribution AS (
        SELECT
            ss.region,
            ss.store_key,
            ss.store_name,
            ss.store_sales,
            rt.region_sales,
            (ss.store_sales * 100.0 / rt.region_sales) AS contribution_pct
        FROM store_sales ss
        JOIN region_total rt ON ss.region = rt.region
    )
    SELECT
        c.region,
        c.store_name,
        ROUND(c.contribution_pct::numeric, 2) AS contribution_pct
    FROM contribution c
    WHERE c.contribution_pct < (
        SELECT AVG(c2.contribution_pct)
        FROM contribution c2
        WHERE c2.region = c.region
    )
    ORDER BY c.region, contribution_pct ASC;
    """

    # Q3
    q3 = """
    WITH customer_orders AS (
        SELECT
            o.customer_key,
            d.full_date::date AS order_date
        FROM orders o
        JOIN dim_date d ON o.order_date_key = d.date_key
    ),
    ranked AS (
        SELECT
            customer_key,
            order_date,
            LEAD(order_date) OVER (
                PARTITION BY customer_key
                ORDER BY order_date
            ) AS next_order_date,
            ROW_NUMBER() OVER (
                PARTITION BY customer_key
                ORDER BY order_date
            ) AS rn
        FROM customer_orders
    )
    SELECT
        c.customer_id,
        c.first_name,
        c.last_name,
        r.order_date AS first_order_date,
        r.next_order_date AS second_order_date,
        (r.next_order_date - r.order_date) AS days_between
    FROM ranked r
    JOIN dim_customer c ON r.customer_key = c.customer_key
    WHERE r.rn = 1
      AND r.next_order_date IS NOT NULL
      AND (r.next_order_date - r.order_date) <= 30
    ORDER BY c.customer_id;
    """

    with engine.connect() as conn:
        for idx, sql in enumerate([q1, q2, q3], start=1):
            df = pd.read_sql(text(sql), conn)
            df.to_csv(OUT_DIR / f"q{idx}_result.csv", index=False)
            print(f" Saved Postgres result: {OUT_DIR / f'q{idx}_result.csv'}")

def main():
    engine = get_engine()
    load_csvs_to_postgres(engine)
    run_queries(engine)

if __name__ == "__main__":
    main()
