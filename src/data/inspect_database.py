from src.data.mysql_connection import create_connection

def inspect_database():

    connection = create_connection()

    if connection is None:
        print("Database connection failed.")
        return

    try:
        cursor = connection.cursor()

        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()

        print("\n========== DEMANDIQ DATABASE ==========")

        if not tables:
            print("No tables found.")
            return

        for table in tables:

            table_name = table[0]

            print(f"\nTable: {table_name}")

            # Get table structure
            cursor.execute(f"DESCRIBE `{table_name}`")
            columns = cursor.fetchall()

            print("Columns:")

            for column in columns:
                print(f"  {column[0]} - {column[1]}")

            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM `{table_name}`")
            count = cursor.fetchone()[0]

            print(f"Total records: {count}")

        print("\nDatabase inspection completed!")

    except Exception as error:
        print("Error:", error)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    inspect_database()