import pandas as pd

fact_sales   = pd.read_csv("Data/fact_sales.csv")
dim_store    = pd.read_csv("Data/dim_store.csv")
dim_product  = pd.read_csv("Data/dim_product.csv")
dim_date     = pd.read_csv("Data/dim_date.csv")
dim_customer = pd.read_csv("Data/dim_customer.csv")
orders       = pd.read_csv("Data/orders.csv")

print(fact_sales.head())
print(dim_date.head())