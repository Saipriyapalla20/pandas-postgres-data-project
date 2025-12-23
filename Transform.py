import pandas as pd

fact_sales   = pd.read_csv("Data/fact_sales.csv")
dim_store    = pd.read_csv("Data/dim_store.csv")
dim_product  = pd.read_csv("Data/dim_product.csv")
dim_date     = pd.read_csv("Data/dim_date.csv")
dim_customer = pd.read_csv("Data/dim_customer.csv")
orders       = pd.read_csv("Data/orders.csv")


q1_step1 = fact_sales.merge(
    dim_store[["store_key", "region"]],
    on="store_key",
    how="inner"
)

q1_step2 = q1_step1.merge(
    dim_product[["product_key", "category"]],
    on="product_key",
    how="inner"
)

q1_result = (
    q1_step2
    .groupby(["region", "category"], as_index=False)["total_amount"]
    .sum()
    .rename(columns={"total_amount": "total_sales"})
    .sort_values(["region", "total_sales"], ascending=[True, False])
)
print(q1_result.head(10))
