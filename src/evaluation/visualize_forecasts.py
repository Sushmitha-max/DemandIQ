from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

# Load forecast summaries
daily = pd.read_csv(
    DATA_DIR / "forecast_summary_by_date.csv",
    parse_dates=["sales_date"]
)

stores = pd.read_csv(
    DATA_DIR / "forecast_summary_by_store.csv"
)

families = pd.read_csv(
    DATA_DIR / "forecast_summary_by_product_family.csv"
)

# 1. Daily forecast trend
plt.figure(figsize=(12, 5))
sns.lineplot(
    data=daily,
    x="sales_date",
    y="total_predicted_sales",
    marker="o"
)
plt.title("Daily Predicted Sales")
plt.xlabel("Forecast Date")
plt.ylabel("Predicted Sales")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "daily_forecast.png", dpi=300)
plt.show()

# 2. Top 10 stores by predicted sales

top_stores = (
    stores.nlargest(10, "total_predicted_sales")
    .sort_values("total_predicted_sales", ascending=True)
)

plt.figure(figsize=(12, 6))

plt.barh(
    top_stores["store_nbr"].astype(str),
    top_stores["total_predicted_sales"]
)

plt.title("Top 10 Stores by Predicted Sales")
plt.xlabel("Total Predicted Sales")
plt.ylabel("Store Number")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_10_stores_forecast.png",
    dpi=300
)

plt.show()

# 3. Top 10 product families by predicted sales

top_families = (
    families.nlargest(10, "total_predicted_sales")
    .sort_values("total_predicted_sales", ascending=True)
)

plt.figure(figsize=(12, 6))

plt.barh(
    top_families["product_family_id"].astype(str),
    top_families["total_predicted_sales"]
)

plt.title("Top 10 Product Families by Predicted Sales")
plt.xlabel("Total Predicted Sales")
plt.ylabel("Product Family ID")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_10_product_families_forecast.png",
    dpi=300
)

plt.show()

print("Forecast visualisation completed.")
print(f"Charts saved in: {OUTPUT_DIR}") 