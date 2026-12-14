from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================
# DEMANDIQ FEATURE VALIDATION
# ==========================================

INPUT_FILE = Path("data/processed/demandiq_features.csv")

GROUP_COLUMNS = ["store_nbr", "product_family_id"]

REQUIRED_COLUMNS = [
    "sales_date",
    "store_nbr",
    "product_family_id",
    "sales",
    "onpromotion",
    "year",
    "month",
    "day",
    "day_of_week",
    "week_of_year",
    "quarter",
    "is_weekend",
    "month_sin",
    "month_cos",
    "sales_lag_1",
    "sales_lag_7",
    "sales_lag_14",
    "sales_lag_28",
    "sales_rolling_mean_7",
    "sales_rolling_mean_28"
]


# ==========================================
# 1. LOAD FEATURE DATASET
# ==========================================

def load_data():

    print("\nDEMANDIQ FEATURE VALIDATION")
    print("=" * 55)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Feature dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(
        INPUT_FILE,
        parse_dates=["sales_date"]
    )

    print("Feature dataset loaded successfully!")
    print("Dataset shape:", df.shape)

    return df


# ==========================================
# 2. VALIDATE REQUIRED COLUMNS
# ==========================================

def validate_columns(df):

    print("\n1. COLUMN VALIDATION")
    print("-" * 40)

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        print("Missing columns:", missing_columns)
        raise ValueError("Required columns are missing!")

    print("All required columns are present!")
    print("Total columns:", len(df.columns))


# ==========================================
# 3. CHECK DUPLICATE RECORDS
# ==========================================

def validate_duplicates(df):

    print("\n2. DUPLICATE VALIDATION")
    print("-" * 40)

    duplicates = df.duplicated(
        subset=GROUP_COLUMNS + ["sales_date"]
    ).sum()

    print("Duplicate store-product-date records:", duplicates)

    if duplicates > 0:
        raise ValueError("Duplicate records detected!")

    print("No duplicate records found!")


# ==========================================
# 4. CHECK MISSING VALUES
# ==========================================

def validate_missing_values(df):

    print("\n3. MISSING VALUE VALIDATION")
    print("-" * 40)

    missing = df.isnull().sum()

    print(missing[missing > 0])

    critical_columns = [
        "sales_date",
        "store_nbr",
        "product_family_id",
        "sales",
        "onpromotion"
    ]

    critical_missing = df[critical_columns].isnull().sum()

    if critical_missing.any():
        raise ValueError(
            "Missing values found in critical columns!"
        )

    print("\nCritical columns contain no missing values!")

    print(
        "Missing lag and rolling values are expected "
        "at the beginning of each time series."
    )


# ==========================================
# 5. CHECK SALES VALUES
# ==========================================

def validate_sales(df):

    print("\n4. SALES VALIDATION")
    print("-" * 40)

    negative_sales = (df["sales"] < 0).sum()

    print("Negative sales records:", negative_sales)

    if negative_sales > 0:
        raise ValueError("Negative sales values detected!")

    print("No negative sales values found!")


# ==========================================
# 6. CHECK DATE FEATURES
# ==========================================

def validate_date_features(df):

    print("\n5. DATE FEATURE VALIDATION")
    print("-" * 40)

    date = df["sales_date"]

    checks = {
        "year": date.dt.year,
        "month": date.dt.month,
        "day": date.dt.day,
        "day_of_week": date.dt.day_of_week,
        "quarter": date.dt.quarter,
        "is_weekend": (date.dt.day_of_week >= 5).astype("int8")
    }

    for column, expected in checks.items():

        valid = np.array_equal(
            df[column].to_numpy(),
            expected.to_numpy()
        )

        print(f"{column}: {'PASS' if valid else 'FAIL'}")

        if not valid:
            raise ValueError(
                f"Incorrect date feature: {column}"
            )

    print("Date features validated successfully!")


# ==========================================
# 7. CHECK LAG AND ROLLING FEATURES
# ==========================================

def validate_temporal_features(df):

    print("\n6. LAG AND ROLLING FEATURE VALIDATION")
    print("-" * 40)

    # Select one complete store-product group
    group = next(
        iter(df.groupby(GROUP_COLUMNS, sort=False))
    )[1].copy()

    group = group.sort_values("sales_date")

    # Validate lag features
    for lag in [1, 7, 14, 28]:

        column = f"sales_lag_{lag}"

        expected = group["sales"].shift(lag)

        valid = np.allclose(
            group[column].to_numpy(dtype=float),
            expected.to_numpy(dtype=float),
            equal_nan=True,
            rtol=1e-5,
            atol=1e-6
        )

        print(f"{column}: {'PASS' if valid else 'FAIL'}")

        if not valid:
            raise ValueError(
                f"Lag feature validation failed: {column}"
            )

    # Validate rolling features
    for window in [7, 28]:

        column = f"sales_rolling_mean_{window}"

        expected = (
            group["sales"]
            .shift(1)
            .rolling(window=window, min_periods=1)
            .mean()
        )

        valid = np.allclose(
            group[column].to_numpy(dtype=float),
            expected.to_numpy(dtype=float),
            equal_nan=True,
            rtol=1e-5,
            atol=1e-6
        )

        print(f"{column}: {'PASS' if valid else 'FAIL'}")

        if not valid:
            raise ValueError(
                f"Rolling feature validation failed: {column}"
            )

    print("Temporal features validated successfully!")


# ==========================================
# 8. DATASET SUMMARY
# ==========================================

def dataset_summary(df):

    print("\n7. DATASET SUMMARY")
    print("-" * 40)

    print("Total records:", len(df))

    print(
        "Date range:",
        df["sales_date"].min(),
        "to",
        df["sales_date"].max()
    )

    print(
        "Unique stores:",
        df["store_nbr"].nunique()
    )

    print(
        "Unique product families:",
        df["product_family_id"].nunique()
    )

    print(
        "Unique store-product combinations:",
        df[GROUP_COLUMNS].drop_duplicates().shape[0]
    )


# ==========================================
# 9. MAIN EXECUTION
# ==========================================

def main():

    df = load_data()

    validate_columns(df)

    validate_duplicates(df)

    validate_missing_values(df)

    validate_sales(df)

    validate_date_features(df)

    validate_temporal_features(df)

    dataset_summary(df)

    print("\n" + "=" * 55)
    print("DEMANDIQ FEATURE VALIDATION COMPLETED!")
    print("=" * 55)


if __name__ == "__main__":
    main()