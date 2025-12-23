import pandas as pd

fact_sales   = pd.read_csv("Data/fact_sales.csv")
dim_store    = pd.read_csv("Data/dim_store.csv")
dim_product  = pd.read_csv("Data/dim_product.csv")
dim_date     = pd.read_csv("Data/dim_date.csv")
dim_customer = pd.read_csv("Data/dim_customer.csv")
orders       = pd.read_csv("Data/orders.csv")

q3_orders = orders.merge(
    dim_date[["date_key", "full_date"]],
    left_on="order_date_key",
    right_on="date_key",
    how="inner"
).drop(columns=["date_key"])

q3_orders["full_date"] = pd.to_datetime(q3_orders["full_date"])
q3_orders = q3_orders.sort_values(["customer_key", "full_date"])

q3_orders["next_order_date"] = q3_orders.groupby("customer_key")["full_date"].shift(-1)

q3_first = q3_orders.groupby("customer_key", as_index=False).first()

q3_first["days_between"] = (q3_first["next_order_date"] - q3_first["full_date"]).dt.days

q3_filtered = q3_first[
    q3_first["next_order_date"].notna() &
    (q3_first["days_between"] <= 30)
]

q3_result = q3_filtered.merge(
    dim_customer[["customer_key", "customer_id", "first_name", "last_name"]],
    on="customer_key",
    how="inner"
).loc[:, ["customer_id", "first_name", "last_name", "full_date", "next_order_date", "days_between"]] \
 .rename(columns={"full_date": "first_order_date", "next_order_date": "second_order_date"}) \
 .sort_values("customer_id")

print(q3_result.head(20))
