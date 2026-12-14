import csv
import math
from pathlib import Path

from src.data.mysql_connection import create_connection


# Project paths
ROOT_DIR = Path(__file__).resolve().parents[2]

OUTPUT_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "daily_sales_clean.csv"

CHUNK_SIZE = 50000

QUERY = """
SELECT
    sales_date,
    store_nbr,
    product_family_id,
    sales,
    onpromotion
FROM daily_sales
"""


def preprocess_data():

    connection = None
    cursor = None

    total_read = 0
    total_saved = 0
    total_invalid = 0

    try:

        connection = create_connection()

        if connection is None:
            raise ConnectionError("MySQL connection failed.")

        cursor = connection.cursor()
        cursor.execute(QUERY)

        columns = [column[0] for column in cursor.description]

        expected_columns = [
            "sales_date",
            "store_nbr",
            "product_family_id",
            "sales",
            "onpromotion"
        ]

        if columns != expected_columns:
            raise ValueError(
                f"Unexpected columns: {columns}"
            )

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        with open(
            OUTPUT_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow(expected_columns)

            while True:

                rows = cursor.fetchmany(CHUNK_SIZE)

                if not rows:
                    break

                for row in rows:

                    total_read += 1

                    sales_date, store, family, sales, promotion = row

                    # Check required values
                    if any(
                        value is None
                        for value in row
                    ):
                        total_invalid += 1
                        continue

                    # Validate sales
                    try:
                        sales = float(sales)

                        if not math.isfinite(sales):
                            total_invalid += 1
                            continue

                    except (ValueError, TypeError):
                        total_invalid += 1
                        continue

                    # Preserve valid records
                    writer.writerow([
                        sales_date,
                        store,
                        family,
                        sales,
                        promotion
                    ])

                    total_saved += 1

                print(
                    f"Processed: {total_read:,} | "
                    f"Saved: {total_saved:,}"
                )

        print("\n========== PREPROCESSING SUMMARY ==========")

        print("Total rows read:", f"{total_read:,}")
        print("Valid rows saved:", f"{total_saved:,}")
        print("Invalid rows skipped:", f"{total_invalid:,}")

        print("Output file:", OUTPUT_FILE)

        print("\nDemandIQ preprocessing completed!")

    except Exception as error:

        print("Preprocessing failed:", error)

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None and connection.is_connected():
            connection.close()

        print("MySQL connection closed.")


if __name__ == "__main__":
    preprocess_data()