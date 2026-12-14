import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

def create_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        if connection.is_connected():
            print("DemandIQ MySQL connection successful!")
            return connection

    except mysql.connector.Error as error:
        print("MySQL connection failed:", error)
        return None