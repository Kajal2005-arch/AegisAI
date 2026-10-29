
import os
import mysql.connector
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USERNAME"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "aegis_ai"),
}

if not all([DB_CONFIG["user"], DB_CONFIG["password"]]):
    raise RuntimeError(
        "Missing DB_USERNAME or DB_PASSWORD in your local .env file."
    )

conn = None

try:
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # 1. Load captured network traffic into Network_Log
    traffic_df = pd.read_csv("captured_traffic.csv")

    for _, row in traffic_df.iterrows():
        cursor.execute(
            """INSERT INTO Network_Log
               (Source_IP, Destination_IP, Protocol, Timestamp, Status)
               VALUES (%s, %s, %s, %s, %s)""",
            (
                row["src_ip"],
                row["dst_ip"],
                row["protocol"],
                row["timestamp"],
                "Normal",
            ),
        )

    print(f"Inserted {len(traffic_df)} rows into Network_Log")

    # 2. Load vulnerability findings into Vulnerability_Report
    vuln_df = pd.read_csv("vulnerability_report.csv")

    for _, row in vuln_df.iterrows():
        cursor.execute(
            """INSERT INTO Vulnerability_Report
               (CVE_ID, Severity, Description, Detection_Date)
               VALUES (%s, %s, %s, %s)""",
            (
                row["cve_id"],
                row["severity"],
                row["description"],
                datetime.now().date(),
            ),
        )

    print(f"Inserted {len(vuln_df)} rows into Vulnerability_Report")

    # 3. Log the malware detection result
    cursor.execute(
        """INSERT INTO Malware_Report
           (File_Name, YARA_Result, VirusTotal_Status, Scan_Time)
           VALUES (%s, %s, %s, %s)""",
        (
            "eicar.com",
            "Detect_EICAR (matched)",
            "60/66 engines flagged malicious",
            datetime.now(),
        ),
    )

    print("Inserted 1 row into Malware_Report")

    conn.commit()
    print("\nAll data committed to the database successfully.")

except Exception:
    if conn is not None and conn.is_connected():
        conn.rollback()
    raise

finally:
    if conn is not None and conn.is_connected():
        conn.close()
