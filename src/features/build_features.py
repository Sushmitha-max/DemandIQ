from pathlib import Path
import pandas as pd
import numpy as np

# ==========================================
# DEMANDIQ FEATURE ENGINEERING
# ==========================================

INPUT_FILE = Path("data/processed/daily_sales_clean.csv")

OUTPUT_FILE = Path("data/processed/demandiq_features.csv")

# Store and product identifiers
GROUP_COLUMNS = ["store_nbr", "product_family_id"]

# ==========================================
# 1. LOAD PROCESSED DATA
# ==========================================

def load_data():

    print("\nDEMANDIQ FEATURE ENGINEERING")
    print("=" * 50)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    df = pd.read_csv(
        INPUT_FILE,
        parse_dates=["sales_date"]
    )

    required_columns = [
        "sales_date",
        "store_nbr",
        "product_family_id",
        "sales",
        "onpromotion"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    print("Data loaded successfully!")
    print("Original shape:", df.shape)

    return df


# ==========================================
# 2. PREPARE DATA
# ==========================================

def prepare_data(df):

    print("\nPreparing data...")

    df["sales_date"] = pd.to_datetime(
        df["sales_date"]
    )

    df["sales"] = pd.to_numeric(
        df["sales"], errors="raise"
    )

    df["onpromotion"] = pd.to_numeric(
        df["onpromotion"], errors="raise"
    )

    df = df.sort_values(
        GROUP_COLUMNS + ["sales_date"]
    ).reset_index(drop=True)

    print("Data sorted successfully!")

    return df


# ==========================================
# 3. CREATE DATE FEATURES
# ==========================================

def create_date_features(df):

    print("\nCreating date features...")

    date = df["sales_date"]

    df["year"] = date.dt.year.astype("int16")

    df["month"] = date.dt.month.astype("int8")

    df["day"] = date.dt.day.astype("int8")

    df["day_of_week"] = (
        date.dt.day_of_week.astype("int8")
    )

    df["week_of_year"] = (
        date.dt.isocalendar().week.astype("int16")
    )

    df["quarter"] = (
        date.dt.quarter.astype("int8")
    )

    df["is_weekend"] = (
        date.dt.day_of_week >= 5
    ).astype("int8")

    # Cyclical month features

    df["month_sin"] = np.sin(
        2 * np.pi * df["month"] / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * df["month"] / 12
    )

    print("Date features created!")

    return df


# ==========================================
# 4. CREATE SALES LAG FEATURES
# ==========================================

def create_lag_features(df):

    print("\nCreating sales lag features...")

    grouped_sales = df.groupby(
        GROUP_COLUMNS,
        sort=False
    )["sales"]

    lag_periods = [1, 7, 14, 28]

    for lag in lag_periods:

        column_name = f"sales_lag_{lag}"

        df[column_name] = grouped_sales.shift(lag)

        print(f"Created {column_name}")

    return df


# ==========================================
# 5. CREATE ROLLING FEATURES
# ==========================================

def create_rolling_features(df):

    print("\nCreating rolling features...")

    for window in [7, 28]:

        column_name = f"sales_rolling_mean_{window}"

        df[column_name] = (
            df.groupby(
                GROUP_COLUMNS,
                sort=False
            )["sales"]
            .transform(
                lambda series: series.shift(1)
                .rolling(
                    window=window,
                    min_periods=1
                )
                .mean()
            )
        )

        print(f"Created {column_name}")

    return df


# ==========================================
# 6. SAVE FEATURE DATASET
# ==========================================

def save_features(df):

    print("\nSaving engineered features...")

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nFEATURE ENGINEERING SUMMARY")
    print("=" * 50)

    print("Final dataset shape:", df.shape)

    print("\nFeature columns:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nOutput file:", OUTPUT_FILE)

    print("\nDemandIQ feature engineering completed!")


# ==========================================
# 7. MAIN EXECUTION
# ==========================================

def main():

    df = load_data()

    df = prepare_data(df)

    df = create_date_features(df)

    df = create_lag_features(df)

    df = create_rolling_features(df)

    save_features(df)


if __name__ == "__main__":
    main()