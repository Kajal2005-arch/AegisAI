from scapy.all import sniff, IP
import csv
from datetime import datetime

PROTOCOL_NAMES = {6: "TCP", 17: "UDP", 1: "ICMP"}

captured_data = []

def process_packet(packet):
    if packet.haslayer(IP):
        row = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "src_ip": packet[IP].src,
            "dst_ip": packet[IP].dst,
            "protocol": PROTOCOL_NAMES.get(packet[IP].proto, str(packet[IP].proto)),
            "size": len(packet)
        }
        captured_data.append(row)
        print(f"{row['src_ip']} -> {row['dst_ip']} | {row['protocol']} | {row['size']} bytes")

print("Starting capture... open a website in your browser now.")
sniff(count=30, prn=process_packet)

with open("captured_traffic.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["timestamp", "src_ip", "dst_ip", "protocol", "size"])
    writer.writeheader()
    writer.writerows(captured_data)

print(f"\nSaved {len(captured_data)} packets to captured_traffic.csv")