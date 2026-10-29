import os
from dotenv import load_dotenv

load_dotenv()
from flask import Flask, render_template, jsonify
import mysql.connector

app = Flask(__name__)

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USERNAME", "root"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "aegis_ai")
    )

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/api/summary")
def summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Threat_Detection")
    threat_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Vulnerability_Report")
    vuln_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Malware_Report")
    malware_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Network_Log")
    log_count = cursor.fetchone()[0]

    conn.close()
    return jsonify({
        "active_threats": threat_count,
        "vulnerabilities": vuln_count,
        "malware_detections": malware_count,
        "packets_captured": log_count
    })

@app.route("/api/network_log")
def network_log():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Network_Log ORDER BY Log_ID DESC LIMIT 10")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

@app.route("/api/vulnerabilities")
def vulnerabilities():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Vulnerability_Report")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

@app.route("/api/malware")
def malware():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Malware_Report")
    rows = cursor.fetchall()
    conn.close()
    return jsonify(rows)

@app.route("/api/threats")
def threats():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
    SELECT
        t.Threat_ID,
        t.Threat_Type,
        t.Severity,
        n.Source_IP,
        n.Destination_IP,
        t.Detection_Time
    FROM Threat_Detection t
    JOIN Network_Log n
        ON t.Log_ID = n.Log_ID
    ORDER BY t.Detection_Time DESC
    LIMIT 10
""")

if __name__ == "__main__":
    app.run(debug=True)