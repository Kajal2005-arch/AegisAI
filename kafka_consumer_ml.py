import os
import json
from collections import defaultdict, deque
from datetime import datetime
from kafka import KafkaConsumer
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

# Import AegisAI Model Manager for Multi-Model Support
from ml.model_manager import ModelManager

# ==========================
# Initialize Dynamic Model Manager
# ==========================
# Reads MODEL_TYPE from environment (RANDOM_FOREST, DECISION_TREE, SVM, XGBOOST, MLP)
active_model_type = os.environ.get("MODEL_TYPE", "RANDOM_FOREST").strip().upper()
print(f"[*] Initializing AegisAI Model Manager with MODEL_TYPE={active_model_type}")
model_mgr = ModelManager(model_type=active_model_type)

# ==========================
# Connect to Database (Optional / Resilient)
# ==========================
db = None
cursor = None
try:
    db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USERNAME", "root"),
    password=os.environ["DB_PASSWORD"],
    database=os.getenv("DB_NAME", "aegis_ai")
)
    cursor = db.cursor()
    print("[+] Connected to MySQL database successfully.\n")
except mysql.connector.Error as err:
    print(f"[!] MySQL Connection Notice: {err} (Continuing in streaming/logging mode)")

# ==========================
# Protocol Mapping
# ==========================
PROTOCOL_TO_NUM = {
    "TCP": 6,
    "UDP": 17,
    "ICMP": 1
}

# ==========================
# Live Feature Tracking Window
# ==========================
FREQUENCY_WINDOW_SECONDS = 30
recent_packet_times = defaultdict(deque)
first_seen = {}

# ==========================
# Kafka Consumer Setup
# ==========================
try:
    consumer = KafkaConsumer(
        "network-traffic",
        bootstrap_servers="localhost:9092",
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=True
    )
    print("=" * 70)
    print(f" AegisAI Multi-Model Real-Time ML Consumer Active [Model: {model_mgr.model_info['display_name']}]")
    print(" Listening for Kafka packets on 'network-traffic'...")
    print("=" * 70)
except Exception as e:
    print(f"[!] Kafka Consumer Notice: {e}")
    consumer = []

try:
    for message in consumer:
        packet = message.value
        src_ip = packet.get("src_ip", "127.0.0.1")
        dst_ip = packet.get("dst_ip", "127.0.0.1")
        protocol = packet.get("protocol", "TCP")
        packet_size = packet.get("size", 64)

        now = datetime.now()

        # -------------------------
        # 1. Calculate Rolling Frequency
        # -------------------------
        dq = recent_packet_times[src_ip]
        dq.append(now)
        while dq and (now - dq[0]).total_seconds() > FREQUENCY_WINDOW_SECONDS:
            dq.popleft()
        frequency = len(dq)

        # -------------------------
        # 2. Calculate Flow Duration
        # -------------------------
        if src_ip not in first_seen:
            first_seen[src_ip] = now
        duration = (now - first_seen[src_ip]).total_seconds()
        duration = max(0.0, min(duration, 2.0))

        # -------------------------
        # 3. Model Inference via ModelManager
        # -------------------------
        pred_result = model_mgr.predict({
            "packet_size": packet_size,
            "protocol": protocol,
            "duration": duration,
            "frequency": frequency
        })

        label = pred_result["label"]
        severity = pred_result["severity"]
        confidence = pred_result["confidence"]

        # -------------------------
        # 4. Save to Database if Connected
        # -------------------------
        log_id = None
        if cursor and db:
            try:
                cursor.execute("""
                    INSERT INTO network_log
                    (Source_IP, Destination_IP, Protocol, Timestamp, Status)
                    VALUES (%s, %s, %s, NOW(), %s)
                """, (src_ip, dst_ip, protocol, "Captured"))
                db.commit()
                log_id = cursor.lastrowid

                cursor.execute("""
                    INSERT INTO threat_detection
                    (Log_ID, Threat_Type, Severity, Detection_Time)
                    VALUES (%s, %s, %s, NOW())
                """, (log_id, label, severity))
                db.commit()
            except mysql.connector.Error as err:
                print(f"[!] DB insert warning: {err}")

        # -------------------------
        # 5. Telemetry Display
        # -------------------------
        print("-" * 70)
        print(f"Model Active   : {model_mgr.model_info['display_name']} ({model_mgr.model_type})")
        print(f"Source IP      : {src_ip} -> Destination IP: {dst_ip} | Protocol: {protocol}")
        print(f"Features       : Size: {packet_size}B | Freq: {frequency} | Duration: {duration:.2f}s")
        print(f"Classification : {label} (Severity: {severity}, Confidence: {confidence:.2%})")
        print("-" * 70)

except KeyboardInterrupt:
    print("\n[!] Stopping AegisAI ML Consumer...")
finally:
    if cursor:
        cursor.close()
    if db:
        db.close()