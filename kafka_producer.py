from scapy.all import sniff, IP
from kafka import KafkaProducer
import json
from datetime import datetime

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

PROTOCOL_NAMES = {6: "TCP", 17: "UDP", 1: "ICMP"}

def process_packet(packet):
    if packet.haslayer(IP):
        packet_data = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "src_ip": packet[IP].src,
            "dst_ip": packet[IP].dst,
            "protocol": PROTOCOL_NAMES.get(packet[IP].proto, str(packet[IP].proto)),
            "size": len(packet)
        }
        producer.send("network-traffic", packet_data)
        print(f"Sent to Kafka: {packet_data['src_ip']} -> {packet_data['dst_ip']} | {packet_data['size']} bytes")

print("Capturing packets and streaming to Kafka topic 'network-traffic'...")
print("Open a website in your browser now.")
sniff(count=20, prn=process_packet)

producer.flush()
print("\nDone. All packets sent to Kafka.")