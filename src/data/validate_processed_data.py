import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

FILE_PATH = (
    ROOT_DIR
    / "data"
    / "processed"
    / "daily_sales_clean.csv"
)

print("\nDEMANDIQ PROCESSED DATA VALIDATION")
print("=" * 45)

# Read the processed dataset
df = pd.read_csv(FILE_PATH)

# 1. Dataset dimensions
print("\n1. DATASET SHAPE")
print(df.shape)

# 2. Column information
print("\n2. COLUMN NAMES")
print(df.columns.tolist())

# 3. Missing values
print("\n3. MISSING VALUES")
print(df.isnull().sum())

# 4. Duplicate records
print("\n4. DUPLICATE RECORDS")
print(df.duplicated().sum())

# 5. Data types
print("\n5. DATA TYPES")
print(df.dtypes)

# 6. Sales statistics
print("\n6. SALES STATISTICS")
print(df["sales"].describe())

# 7. Negative sales
print("\n7. NEGATIVE SALES")
print((df["sales"] < 0).sum())

# 8. Date range
df["sales_date"] = pd.to_datetime(df["sales_date"])

print("\n8. DATE RANGE")
print("First date:", df["sales_date"].min())
print("Last date:", df["sales_date"].max())

print("\nValidation completed!")