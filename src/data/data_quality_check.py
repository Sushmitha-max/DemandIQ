import pandas as pd
from pathlib import Path

RAW_FOLDER = Path("data/raw")

def find_file(filename):
    matches = list(RAW_FOLDER.rglob(filename))

    if not matches:
        raise FileNotFoundError(f"{filename} not found")

    return matches[0]


def inspect_data_quality():

    train_path = find_file("train.csv")
    stores_path = find_file("stores.csv")

    print("\n========== DEMANDIQ DATA QUALITY ==========")

    total_rows = 0
    missing_values = {}
    families = set()
    sales_min = float("inf")
    sales_max = float("-inf")
    min_date = None
    max_date = None

    for chunk in pd.read_csv(train_path, chunksize=200000):

        total_rows += len(chunk)

        for column, count in chunk.isnull().sum().items():
            missing_values[column] = (
                missing_values.get(column, 0) + count
            )

        families.update(chunk["family"].dropna().unique())

        sales_min = min(sales_min, chunk["sales"].min())
        sales_max = max(sales_max, chunk["sales"].max())

        chunk_dates = pd.to_datetime(chunk["date"])

        chunk_min = chunk_dates.min()
        chunk_max = chunk_dates.max()

        min_date = chunk_min if min_date is None else min(min_date, chunk_min)
        max_date = chunk_max if max_date is None else max(max_date, chunk_max)

    stores = pd.read_csv(stores_path)

    print("\n1. SALES DATA")
    print("Total records:", total_rows)
    print("Date range:", min_date, "to", max_date)
    print("Minimum sales:", sales_min)
    print("Maximum sales:", sales_max)

    print("\n2. PRODUCT FAMILIES")
    print("Unique families:", len(families))

    for family in sorted(families):
        print("-", family)

    print("\n3. STORE DATA")
    print("Total stores:", len(stores))
    print("Unique store IDs:", stores["store_nbr"].nunique())

    print("\n4. MISSING VALUES IN TRAIN DATA")

    for column, count in missing_values.items():
        print(f"{column}: {count}")

    print("\nData quality inspection completed!")


if __name__ == "__main__":
    inspect_data_quality()