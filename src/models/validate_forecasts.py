from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

FORECAST_FILE = (
    PROJECT_ROOT / "data" / "processed" / "test_forecasts.csv"
)

df = pd.read_csv(FORECAST_FILE, parse_dates=["sales_date"])

print("FORECAST DATA VALIDATION")
print("=" * 50)

# 1. Dataset structure
print("\n1. Dataset shape:")
print(df.shape)

# 2. Date range
print("\n2. Forecast date range:")
print("Start:", df["sales_date"].min())
print("End:", df["sales_date"].max())
print("Unique dates:", df["sales_date"].nunique())

# 3. Store and product coverage
print("\n3. Store and product coverage:")
print("Unique stores:", df["store_nbr"].nunique())
print("Unique product families:", df["product_family_id"].nunique())

# 4. Duplicate records
duplicate_count = df.duplicated(
    subset=["sales_date", "store_nbr", "product_family_id"]
).sum()

print("\n4. Duplicate store-product-date records:")
print(duplicate_count)

# 5. Missing values
print("\n5. Missing values:")
print(df.isnull().sum().sum())

# 6. Infinite values
numeric_df = df.select_dtypes(include="number")
infinite_count = np.isinf(numeric_df.to_numpy()).sum()

print("\n6. Infinite numeric values:")
print(infinite_count)

# 7. Prediction checks
predictions = df["predicted_sales"]

print("\n7. Prediction validation:")
print("Missing predictions:", predictions.isna().sum())
print("Negative predictions:", (predictions < 0).sum())
print("Minimum prediction:", predictions.min())
print("Maximum prediction:", predictions.max())
print("Average prediction:", predictions.mean())
print("Median prediction:", predictions.median())

# 8. Prediction distribution
print("\n8. Prediction distribution:")
print(predictions.describe())

# 9. Final validation status
checks = {
    "Expected records": len(df) == 28512,
    "Expected forecast dates": df["sales_date"].nunique() == 16,
    "Expected stores": df["store_nbr"].nunique() == 54,
    "Expected product families": df["product_family_id"].nunique() == 33,
    "No duplicate records": duplicate_count == 0,
    "No missing predictions": predictions.notna().all(),
    "No infinite numeric values": infinite_count == 0,
    "No negative predictions": (predictions >= 0).all(),
}

print("\n9. VALIDATION CHECKLIST")
for check, passed in checks.items():
    print(f"{check}: {'PASS' if passed else 'FAIL'}")

print("\nForecast validation completed.")