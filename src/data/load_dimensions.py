import pandas as pd
from pathlib import Path

from src.data.mysql_connection import create_connection


def find_csv(filename):
    matches = list(Path("data/raw").rglob(filename))

    if not matches:
        raise FileNotFoundError(f"{filename} not found")

    return matches[0]


def load_dimensions():

    connection = create_connection()

    if connection is None:
        return

    cursor = connection.cursor()

    try:
        # Load CSV files
        train = pd.read_csv(
            find_csv("train.csv"),
            usecols=["family"]
        )

        stores = pd.read_csv(find_csv("stores.csv"))

        # Create unique product families
        families = sorted(train["family"].dropna().unique())

        family_data = [
            (index, family)
            for index, family in enumerate(families, start=1)
        ]

        # Prepare store records
        store_data = [
            (
                int(row.store_nbr),
                row.city,
                row.state,
                row.type,
                int(row.cluster)
            )
            for row in stores.itertuples(index=False)
        ]

        # Safety check: avoid accidental duplicate imports
        cursor.execute("SELECT COUNT(*) FROM product_families")
        family_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM stores")
        store_count = cursor.fetchone()[0]

        if family_count > 0 or store_count > 0:
            raise RuntimeError(
                "Dimension tables are not empty. "
                "Import stopped to prevent duplicates."
            )

        # Insert product families
        cursor.executemany(
            """
            INSERT INTO product_families
            (product_family_id, family_name)
            VALUES (%s, %s)
            """,
            family_data
        )

        # Insert stores
        cursor.executemany(
            """
            INSERT INTO stores
            (store_nbr, city, state, store_type, cluster)
            VALUES (%s, %s, %s, %s, %s)
            """,
            store_data
        )

        connection.commit()

        print("\nDimension loading successful!")
        print("Product families inserted:", len(family_data))
        print("Stores inserted:", len(store_data))

    except Exception as error:
        connection.rollback()
        print("Loading failed:", error)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    load_dimensions()