from pathlib import Path
import pandas as pd

from src.data.mysql_connection import create_connection


RAW_DIR = Path("data/raw")


def find_csv(filename):
    matches = list(RAW_DIR.rglob(filename))

    if not matches:
        print(f"\nFile not found: {filename}")
        return None

    return matches[0]


def inspect_csv(filename):
    path = find_csv(filename)

    if path is None:
        return

    print(f"\n{'=' * 55}")
    print(f"FILE: {filename}")
    print(f"Path: {path}")

    df = pd.read_csv(path, nrows=5)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nSample records:")
    print(df.head(3).to_string(index=False))


def inspect_database():
    connection = create_connection()

    if connection is None:
        print("MySQL connection failed.")
        return

    cursor = None

    try:
        cursor = connection.cursor()

        print("\n" + "=" * 55)
        print("DEMANDIQ FEATURE DATABASE INSPECTION")

        for table in [
            "daily_sales",
            "stores",
            "product_families"
        ]:
            print(f"\nTABLE: {table}")

            cursor.execute(f"DESCRIBE {table}")

            for column in cursor.fetchall():
                print(column)

        cursor.execute("""
            SELECT
                COUNT(*),
                MIN(sales_date),
                MAX(sales_date)
            FROM daily_sales
        """)

        result = cursor.fetchone()

        print("\nSALES DATA SUMMARY")
        print("Total records:", result[0])
        print("First date:", result[1])
        print("Last date:", result[2])

        cursor.execute("""
            SELECT COUNT(DISTINCT store_nbr)
            FROM daily_sales
        """)

        print("Stores in sales:", cursor.fetchone()[0])

        cursor.execute("""
            SELECT COUNT(DISTINCT product_family_id)
            FROM daily_sales
        """)

        print("Product families in sales:",
              cursor.fetchone()[0])

    finally:
        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":

    print("\nDEMANDIQ FEATURE INPUT INSPECTION")

    files = [
        "train.csv",
        "test.csv",
        "transactions.csv",
        "stores.csv",
        "oil.csv",
        "holidays_events.csv"
    ]

    for filename in files:
        inspect_csv(filename)

    inspect_database()

    print("\nFeature input inspection completed!")
    
    
