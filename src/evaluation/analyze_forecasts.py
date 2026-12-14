from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "test_forecasts.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

# Load forecast data
df = pd.read_csv(INPUT_FILE, parse_dates=["sales_date"])

required_columns = [
    "sales_date",
    "store_nbr",
    "product_family_id",
    "predicted_sales"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# 1. Daily forecast summary
daily_summary = (
    df.groupby("sales_date", as_index=False)
    .agg(
        total_predicted_sales=("predicted_sales", "sum"),
        average_predicted_sales=("predicted_sales", "mean")
    )
)

# 2. Store-level forecast summary
store_summary = (
    df.groupby("store_nbr", as_index=False)
    .agg(
        total_predicted_sales=("predicted_sales", "sum"),
        average_predicted_sales=("predicted_sales", "mean")
    )
    .sort_values("total_predicted_sales", ascending=False)
)

# 3. Product-family forecast summary
family_summary = (
    df.groupby("product_family_id", as_index=False)
    .agg(
        total_predicted_sales=("predicted_sales", "sum"),
        average_predicted_sales=("predicted_sales", "mean")
    )
    .sort_values("total_predicted_sales", ascending=False)
)

# Save summaries
daily_summary.to_csv(
    OUTPUT_DIR / "forecast_summary_by_date.csv", index=False
)

store_summary.to_csv(
    OUTPUT_DIR / "forecast_summary_by_store.csv", index=False
)

family_summary.to_csv(
    OUTPUT_DIR / "forecast_summary_by_product_family.csv", index=False
)

# Display key findings
print("FORECAST BUSINESS ANALYSIS")
print("=" * 45)

print("\nOverall forecast:")
print(f"Total predicted sales: {df['predicted_sales'].sum():,.2f}")
print(f"Average predicted sales per record: {df['predicted_sales'].mean():,.2f}")

print("\nTop 5 stores:")
print(store_summary.head(5).to_string(index=False))

print("\nBottom 5 stores:")
print(store_summary.tail(5).to_string(index=False))

print("\nTop 5 product families:")
print(family_summary.head(5).to_string(index=False))

print("\nDaily forecast summary:")
print(daily_summary.to_string(index=False))

print("\nForecast business analysis completed.")
print(f"Summary files saved in: {OUTPUT_DIR}")