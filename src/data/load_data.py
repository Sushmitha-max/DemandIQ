import pandas as pd
from src.data.mysql_connection import create_connection

# Connect to MySQL
connection = create_connection()

if connection:
    cursor = None

    try:
        # Create cursor
        cursor = connection.cursor(dictionary=True)

        # SQL query
        query = "SELECT * FROM daily_sales LIMIT 10"

        cursor.execute(query)

        # Fetch records
        records = cursor.fetchall()

        # Convert records into DataFrame
        df = pd.DataFrame(records)

        print("\nDEMANDIQ DATA LOADING")
        print("======================")

        print("\nFirst 10 Records:")
        print(df)

        print("\nDataset Shape:")
        print(df.shape)

        print("\nColumn Names:")
        print(df.columns.tolist())

        print("\nData loading successful!")

    except Exception as error:
        print("Data loading failed:", error)

    finally:
        if cursor:
            cursor.close()

        connection.close()
        print("\nMySQL connection closed.")

else:
    print("Unable to connect to database.")