import pandas as pd
from pathlib import Path
from decimal import Decimal

from src.data.mysql_connection import create_connection


CHUNK_SIZE = 10000


def find_train_file():
    matches = list(Path("data/raw").rglob("train.csv"))

    if not matches:
        raise FileNotFoundError("train.csv not found")

    return matches[0]


def load_sales():

    connection = create_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        # 1. Get product family mappings
        cursor.execute("""
            SELECT product_family_id, family_name
            FROM product_families
        """)

        family_map = {
            name: family_id
            for family_id, name in cursor.fetchall()
        }

        # 2. Get valid store IDs
        cursor.execute("SELECT store_nbr FROM stores")

        store_ids = {
            int(row[0]) for row in cursor.fetchall()
        }

        print("\n========== DEMANDIQ SALES LOADER ==========")
        print("Product families:", len(family_map))
        print("Stores:", len(store_ids))

        # 3. Locate training dataset
        train_path = find_train_file()

        print("Dataset:", train_path)
        print("Chunk size:", CHUNK_SIZE)

        total_read = 0
        total_inserted = 0
        total_skipped = 0

        # 4. Read CSV in chunks
        for chunk_number, chunk in enumerate(
            pd.read_csv(train_path, chunksize=CHUNK_SIZE),
            start=1
        ):

            required_columns = [
                "id", "date", "store_nbr",
                "family", "sales", "onpromotion"
            ]

            if list(chunk.columns) != required_columns:
                raise ValueError(
                    f"Unexpected CSV columns: {list(chunk.columns)}"
                )

            if chunk.isnull().any().any():
                raise ValueError(
                    f"Missing values found in chunk {chunk_number}"
                )

            # Convert dates
            chunk["date"] = pd.to_datetime(
                chunk["date"], errors="raise"
            ).dt.date

            records = []

            # 5. Convert CSV rows into MySQL records
            for source_id, date, store, family, sales, promotion in (
                chunk.itertuples(index=False, name=None)
            ):

                if family not in family_map:
                    raise ValueError(
                        f"Unknown product family: {family}"
                    )

                if int(store) not in store_ids:
                    raise ValueError(
                        f"Unknown store ID: {store}"
                    )

                records.append((
                    int(source_id),
                    date,
                    int(store),
                    family_map[family],
                    Decimal(str(sales)).quantize(
                        Decimal("0.01")
                    ),
                    int(promotion)
                ))

            # 6. Insert records safely
            cursor.executemany(
                """
                INSERT IGNORE INTO daily_sales
                (
                    source_id,
                    sales_date,
                    store_nbr,
                    product_family_id,
                    sales,
                    onpromotion
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                records
            )

            inserted = cursor.rowcount

            connection.commit()

            total_read += len(records)
            total_inserted += inserted
            total_skipped += len(records) - inserted

            print(
                f"Chunk {chunk_number}: "
                f"Read {len(records)}, "
                f"Inserted {inserted}"
            )

        # 7. Final verification
        cursor.execute(
            "SELECT COUNT(*) FROM daily_sales"
        )

        database_count = cursor.fetchone()[0]

        print("\n========== IMPORT SUMMARY ==========")
        print("Total rows read:", total_read)
        print("New rows inserted:", total_inserted)
        print("Duplicate rows skipped:", total_skipped)
        print("Total records in MySQL:", database_count)

        print("\nDemandIQ sales loading completed!")

    except Exception as error:
        connection.rollback()
        print("\nSales loading failed:", error)
        print("Previously committed batches remain in MySQL.")

    finally:
        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":
    load_sales()