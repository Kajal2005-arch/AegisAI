
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USERNAME"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "aegis_ai"),
}

if not DB_CONFIG["user"] or not DB_CONFIG["password"]:
    raise RuntimeError(
        "Missing DB_USERNAME or DB_PASSWORD in your local .env file."
    )

conn = None

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES;")

    print("Connected successfully! Tables found:")
    for table in cursor:
        print(" -", table[0])

except mysql.connector.Error:
    print("Database connection or query failed. Check your local configuration.")
    raise

finally:
    if conn is not None and conn.is_connected():
        conn.close()
