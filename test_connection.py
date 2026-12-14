from src.data.mysql_connection import create_connection

connection = create_connection()

if connection:
    connection.close()
    print("Connection closed successfully!")