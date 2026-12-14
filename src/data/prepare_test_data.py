import pandas as pd
from pathlib import Path

from src.data.mysql_connection import create_connection


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

TEST_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "store-sales-time-series-forecasting"
    / "test.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "test_prepared.csv"
)


def prepare_test_data():

    # Load original test dataset
    test_df = pd.read_csv(TEST_FILE)

    test_df["date"] = pd.to_datetime(test_df["date"])

    # Connect to MySQL
    connection = create_connection()

    if connection is None:
        raise ConnectionError("Could not connect to DemandIQ MySQL database.")

    try:
        query = """
            SELECT product_family_id, family_name
            FROM product_families
        """

        family_mapping = pd.read_sql(query, connection)

    finally:
        connection.close()

    # Normalize family names before mapping
    test_df["family"] = test_df["family"].str.strip().str.upper()
    family_mapping["family_name"] = (
        family_mapping["family_name"].str.strip().str.upper()
    )

    # Convert family names into training IDs
    mapping = dict(
        zip(
            family_mapping["family_name"],
            family_mapping["product_family_id"]
        )
    )

    test_df["product_family_id"] = test_df["family"].map(mapping)

    # Validate mapping
    if test_df["product_family_id"].isna().any():
        unknown = test_df.loc[
            test_df["product_family_id"].isna(),
            "family"
        ].unique()

        raise ValueError(f"Unknown product families: {unknown}")

    # Rename columns to match the training dataset
    test_df = test_df.rename(
        columns={
            "date": "sales_date"
        }
    )

    # Save prepared dataset
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    test_df.to_csv(OUTPUT_FILE, index=False)

    print("Test data preparation completed!")
    print("Shape:", test_df.shape)
    print("Missing values:", test_df.isnull().sum().sum())
    print("Unique stores:", test_df["store_nbr"].nunique())
    print("Unique product families:", test_df["product_family_id"].nunique())
    print("Output:", OUTPUT_FILE)

    print("\nFirst five rows:")
    print(test_df.head())


if __name__ == "__main__":
    prepare_test_data()