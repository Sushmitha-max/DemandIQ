import pandas as pd
from pathlib import Path

def inspect_csv_files():

    raw_folder = Path("data/raw")

    csv_files = list(raw_folder.rglob("*.csv"))

    if not csv_files:
        print("No CSV files found!")
        return

    for file in csv_files:

        print("\n" + "=" * 60)
        print("FILE:", file.name)
        print("=" * 60)

        try:
            df = pd.read_csv(file, nrows=5)

            print("\nColumns:")
            print(df.columns.tolist())

            print("\nData types:")
            print(df.dtypes)

            print("\nSample records:")
            print(df.head(3).to_string(index=False))

        except Exception as error:
            print("Error:", error)


if __name__ == "__main__":
    inspect_csv_files()