import pandas as pd

fact_sales   = pd.read_csv("Data/fact_sales.csv")
dim_store    = pd.read_csv("Data/dim_store.csv")
dim_product  = pd.read_csv("Data/dim_product.csv")
dim_date     = pd.read_csv("Data/dim_date.csv")
dim_customer = pd.read_csv("Data/dim_customer.csv")
orders       = pd.read_csv("Data/orders.csv")

q2_store_sales = (
    fact_sales
    .merge(dim_store[["store_key", "store_name", "region"]], on="store_key", how="inner")
    .groupby(["region", "store_key", "store_name"], as_index=False)["total_amount"]
    .sum()
    .rename(columns={"total_amount": "store_sales"})
)

q2_region_total = (
    q2_store_sales
    .groupby("region", as_index=False)["store_sales"]
    .sum()
    .rename(columns={"store_sales": "region_sales"})
)

q2_contrib = q2_store_sales.merge(q2_region_total, on="region", how="inner")

q2_contrib["contribution_pct"] = (q2_contrib["store_sales"] * 100.0) / q2_contrib["region_sales"]

q2_contrib["region_avg_pct"] = q2_contrib.groupby("region")["contribution_pct"].transform("mean")

q2_result = (
    q2_contrib[q2_contrib["contribution_pct"] < q2_contrib["region_avg_pct"]]
    .loc[:, ["region", "store_name", "contribution_pct"]]
    .sort_values(["region", "contribution_pct"], ascending=[True, True])
)

q2_result["contribution_pct"] = q2_result["contribution_pct"].round(2)
print(q2_result.head(20))
