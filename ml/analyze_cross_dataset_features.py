"""
Cross-Dataset Feature Compatibility Analysis: UNSW-NB15 vs. CICIDS2017
======================================================================
This module performs a rigorous, scientific feature-by-feature semantic
compatibility analysis between the UNSW-NB15 (42 features) and CICIDS2017
(68 features) intrusion detection benchmark datasets.

Objective:
Determine whether a scientifically defensible common feature representation
exists for cross-dataset model evaluation, or whether dataset-specific
feature extraction architectures preclude direct zero-shot transfer.
"""

import os
import sys
import json
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Directory Setup
# ---------------------------------------------------------------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")) if "ml" in __file__ else r"C:\Users\Kajol\AegisAI"
MODELS_DIR = os.path.join(BASE_DIR, "models", "cross_dataset")
os.makedirs(MODELS_DIR, exist_ok=True)

OUTPUT_JSON_PATH = os.path.join(MODELS_DIR, "cross_dataset_feature_compatibility.json")


# ---------------------------------------------------------------------------
# Feature Extraction Definitions & Metadata
# ---------------------------------------------------------------------------
UNSW_FEATURES_METADATA = {
    "dur": {"description": "Record total duration", "unit": "seconds", "category": "Flow Timing"},
    "proto": {"description": "Transaction protocol (tcp, udp, etc.)", "unit": "nominal/encoded", "category": "Network Header"},
    "service": {"description": "Application service (http, ftp, etc.)", "unit": "nominal/encoded", "category": "Application Layer"},
    "state": {"description": "TCP connection state (FIN, CON, etc.)", "unit": "nominal/encoded", "category": "TCP State"},
    "spkts": {"description": "Source to destination packet count", "unit": "count", "category": "Volume"},
    "dpkts": {"description": "Destination to source packet count", "unit": "count", "category": "Volume"},
    "sbytes": {"description": "Source to destination transaction bytes", "unit": "bytes", "category": "Volume"},
    "dbytes": {"description": "Destination to source transaction bytes", "unit": "bytes", "category": "Volume"},
    "rate": {"description": "Total packets per second", "unit": "packets/sec", "category": "Rate"},
    "sttl": {"description": "Source to destination time to live", "unit": "count (0-255)", "category": "IP Header"},
    "dttl": {"description": "Destination to source time to live", "unit": "count (0-255)", "category": "IP Header"},
    "sload": {"description": "Source bits per second", "unit": "bits/sec", "category": "Rate"},
    "dload": {"description": "Destination bits per second", "unit": "bits/sec", "category": "Rate"},
    "sloss": {"description": "Source packets retransmitted / dropped", "unit": "count", "category": "TCP State"},
    "dloss": {"description": "Destination packets retransmitted / dropped", "unit": "count", "category": "TCP State"},
    "sinpkt": {"description": "Source inter-packet arrival time", "unit": "milliseconds", "category": "Flow Timing"},
    "dinpkt": {"description": "Destination inter-packet arrival time", "unit": "milliseconds", "category": "Flow Timing"},
    "sjit": {"description": "Source jitter", "unit": "milliseconds", "category": "Flow Timing"},
    "djit": {"description": "Destination jitter", "unit": "milliseconds", "category": "Flow Timing"},
    "swin": {"description": "Source TCP window advertisement value", "unit": "bytes", "category": "TCP State"},
    "stcpb": {"description": "Source TCP base sequence number", "unit": "integer", "category": "TCP State"},
    "dtcpb": {"description": "Destination TCP base sequence number", "unit": "integer", "category": "TCP State"},
    "dwin": {"description": "Destination TCP window advertisement value", "unit": "bytes", "category": "TCP State"},
    "tcprtt": {"description": "TCP setup round-trip time (synack + ackdat)", "unit": "seconds", "category": "TCP State"},
    "synack": {"description": "Time between SYN and SYN_ACK", "unit": "seconds", "category": "TCP State"},
    "ackdat": {"description": "Time between SYN_ACK and ACK", "unit": "seconds", "category": "TCP State"},
    "smean": {"description": "Mean packet size transmitted by source", "unit": "bytes", "category": "Packet Size"},
    "dmean": {"description": "Mean packet size transmitted by destination", "unit": "bytes", "category": "Packet Size"},
    "trans_depth": {"description": "Pipelined depth of HTTP request/response", "unit": "count", "category": "Application Layer"},
    "response_body_len": {"description": "Actual uncompressed HTTP content length", "unit": "bytes", "category": "Application Layer"},
    "ct_srv_src": {"description": "Connections to same service and source in 100-window", "unit": "count", "category": "Connection Neighborhood"},
    "ct_state_ttl": {"description": "Connections with same state and TTL in 100-window", "unit": "count", "category": "Connection Neighborhood"},
    "ct_dst_ltm": {"description": "Connections to same destination in 100-window", "unit": "count", "category": "Connection Neighborhood"},
    "ct_src_dport_ltm": {"description": "Connections from same source to same dport", "unit": "count", "category": "Connection Neighborhood"},
    "ct_dst_sport_ltm": {"description": "Connections to same dest from same sport", "unit": "count", "category": "Connection Neighborhood"},
    "ct_dst_src_ltm": {"description": "Connections with same src and dst IP", "unit": "count", "category": "Connection Neighborhood"},
    "is_ftp_login": {"description": "Binary indicator of FTP login session", "unit": "binary (0/1)", "category": "Application Layer"},
    "ct_ftp_cmd": {"description": "Count of FTP commands in session", "unit": "count", "category": "Application Layer"},
    "ct_flw_http_mthd": {"description": "Count of HTTP methods (GET, POST)", "unit": "count", "category": "Application Layer"},
    "ct_src_ltm": {"description": "Connections from same source IP in 100-window", "unit": "count", "category": "Connection Neighborhood"},
    "ct_srv_dst": {"description": "Connections to same service and destination", "unit": "count", "category": "Connection Neighborhood"},
    "is_sm_ips_ports": {"description": "Binary indicator if src and dst IP/port match", "unit": "binary (0/1)", "category": "IP Header"}
}

CICIDS_FEATURES_METADATA = {
    "Destination Port": {"description": "Destination port of flow", "unit": "integer (0-65535)", "category": "Network Header"},
    "Flow Duration": {"description": "Duration of flow in microseconds", "unit": "microseconds", "category": "Flow Timing"},
    "Total Fwd Packets": {"description": "Total packets in forward direction", "unit": "count", "category": "Volume"},
    "Total Backward Packets": {"description": "Total packets in backward direction", "unit": "count", "category": "Volume"},
    "Total Length of Fwd Packets": {"description": "Total size of packets in forward direction", "unit": "bytes", "category": "Volume"},
    "Total Length of Bwd Packets": {"description": "Total size of packets in backward direction", "unit": "bytes", "category": "Volume"},
    "Fwd Packet Length Max": {"description": "Maximum size of packet in forward direction", "unit": "bytes", "category": "Packet Size"},
    "Fwd Packet Length Min": {"description": "Minimum size of packet in forward direction", "unit": "bytes", "category": "Packet Size"},
    "Fwd Packet Length Mean": {"description": "Mean size of packet in forward direction", "unit": "bytes", "category": "Packet Size"},
    "Fwd Packet Length Std": {"description": "Standard deviation of packet size forward", "unit": "bytes", "category": "Packet Dispersion"},
    "Bwd Packet Length Max": {"description": "Maximum size of packet in backward direction", "unit": "bytes", "category": "Packet Size"},
    "Bwd Packet Length Min": {"description": "Minimum size of packet in backward direction", "unit": "bytes", "category": "Packet Size"},
    "Bwd Packet Length Mean": {"description": "Mean size of packet in backward direction", "unit": "bytes", "category": "Packet Size"},
    "Bwd Packet Length Std": {"description": "Standard deviation of packet size backward", "unit": "bytes", "category": "Packet Dispersion"},
    "Flow Bytes/s": {"description": "Number of flow bytes per second", "unit": "bytes/sec", "category": "Rate"},
    "Flow Packets/s": {"description": "Number of flow packets per second", "unit": "packets/sec", "category": "Rate"},
    "Flow IAT Mean": {"description": "Mean time between two packets in flow", "unit": "microseconds", "category": "Flow Timing"},
    "Flow IAT Std": {"description": "Standard deviation of time between packets", "unit": "microseconds", "category": "Flow Timing"},
    "Flow IAT Max": {"description": "Maximum time between two packets in flow", "unit": "microseconds", "category": "Flow Timing"},
    "Flow IAT Min": {"description": "Minimum time between two packets in flow", "unit": "microseconds", "category": "Flow Timing"},
    "Fwd IAT Total": {"description": "Total time between two forward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Fwd IAT Mean": {"description": "Mean time between two forward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Fwd IAT Std": {"description": "Standard deviation of forward IAT", "unit": "microseconds", "category": "Flow Timing"},
    "Fwd IAT Max": {"description": "Maximum time between two forward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Fwd IAT Min": {"description": "Minimum time between two forward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Bwd IAT Total": {"description": "Total time between two backward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Bwd IAT Mean": {"description": "Mean time between two backward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Bwd IAT Std": {"description": "Standard deviation of backward IAT", "unit": "microseconds", "category": "Flow Timing"},
    "Bwd IAT Max": {"description": "Maximum time between two backward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Bwd IAT Min": {"description": "Minimum time between two backward packets", "unit": "microseconds", "category": "Flow Timing"},
    "Fwd PSH Flags": {"description": "Number of times PSH flag was set forward", "unit": "count", "category": "TCP Flags"},
    "Fwd Header Length": {"description": "Total bytes used for headers in forward direction", "unit": "bytes", "category": "Header Size"},
    "Bwd Header Length": {"description": "Total bytes used for headers in backward direction", "unit": "bytes", "category": "Header Size"},
    "Fwd Packets/s": {"description": "Number of forward packets per second", "unit": "packets/sec", "category": "Rate"},
    "Bwd Packets/s": {"description": "Number of backward packets per second", "unit": "packets/sec", "category": "Rate"},
    "Min Packet Length": {"description": "Minimum packet length across flow", "unit": "bytes", "category": "Packet Size"},
    "Max Packet Length": {"description": "Maximum packet length across flow", "unit": "bytes", "category": "Packet Size"},
    "Packet Length Mean": {"description": "Mean packet length across flow", "unit": "bytes", "category": "Packet Size"},
    "Packet Length Std": {"description": "Standard deviation of packet length", "unit": "bytes", "category": "Packet Dispersion"},
    "Packet Length Variance": {"description": "Variance of packet length across flow", "unit": "bytes^2", "category": "Packet Dispersion"},
    "FIN Flag Count": {"description": "Number of packets with FIN flag", "unit": "count", "category": "TCP Flags"},
    "SYN Flag Count": {"description": "Number of packets with SYN flag", "unit": "count", "category": "TCP Flags"},
    "RST Flag Count": {"description": "Number of packets with RST flag", "unit": "count", "category": "TCP Flags"},
    "PSH Flag Count": {"description": "Number of packets with PSH flag", "unit": "count", "category": "TCP Flags"},
    "ACK Flag Count": {"description": "Number of packets with ACK flag", "unit": "count", "category": "TCP Flags"},
    "URG Flag Count": {"description": "Number of packets with URG flag", "unit": "count", "category": "TCP Flags"},
    "ECE Flag Count": {"description": "Number of packets with ECE flag", "unit": "count", "category": "TCP Flags"},
    "Down/Up Ratio": {"description": "Download and upload ratio", "unit": "ratio", "category": "Volume"},
    "Average Packet Size": {"description": "Average packet size across flow", "unit": "bytes", "category": "Packet Size"},
    "Avg Fwd Segment Size": {"description": "Average segment size forward", "unit": "bytes", "category": "Packet Size"},
    "Avg Bwd Segment Size": {"description": "Average segment size backward", "unit": "bytes", "category": "Packet Size"},
    "Fwd Header Length.1": {"description": "Duplicate forward header length", "unit": "bytes", "category": "Header Size"},
    "Subflow Fwd Packets": {"description": "Average forward packets in subflow", "unit": "count", "category": "Subflow"},
    "Subflow Fwd Bytes": {"description": "Average forward bytes in subflow", "unit": "bytes", "category": "Subflow"},
    "Subflow Bwd Packets": {"description": "Average backward packets in subflow", "unit": "count", "category": "Subflow"},
    "Subflow Bwd Bytes": {"description": "Average backward bytes in subflow", "unit": "bytes", "category": "Subflow"},
    "Init_Win_bytes_forward": {"description": "Total bytes sent in initial window forward", "unit": "bytes", "category": "TCP State"},
    "Init_Win_bytes_backward": {"description": "Total bytes sent in initial window backward", "unit": "bytes", "category": "TCP State"},
    "act_data_pkt_fwd": {"description": "Count of packets with at least 1 byte TCP data payload forward", "unit": "count", "category": "Volume"},
    "min_seg_size_forward": {"description": "Minimum segment size observed forward", "unit": "bytes", "category": "Header Size"},
    "Active Mean": {"description": "Mean time flow was active before becoming idle", "unit": "microseconds", "category": "Flow State"},
    "Active Std": {"description": "Standard deviation of active time", "unit": "microseconds", "category": "Flow State"},
    "Active Max": {"description": "Maximum time flow was active before idle", "unit": "microseconds", "category": "Flow State"},
    "Active Min": {"description": "Minimum time flow was active before idle", "unit": "microseconds", "category": "Flow State"},
    "Idle Mean": {"description": "Mean time flow was idle before becoming active", "unit": "microseconds", "category": "Flow State"},
    "Idle Std": {"description": "Standard deviation of idle time", "unit": "microseconds", "category": "Flow State"},
    "Idle Max": {"description": "Maximum time flow was idle before active", "unit": "microseconds", "category": "Flow State"},
    "Idle Min": {"description": "Minimum time flow was idle before active", "unit": "microseconds", "category": "Flow State"}
}


# ---------------------------------------------------------------------------
# Semantic Mapping Analysis
# ---------------------------------------------------------------------------
def perform_semantic_mapping_analysis():
    """
    Evaluates candidate mappings between UNSW-NB15 and CICIDS2017.
    Categorizes mappings into:
    1. Direct Semantic Matches
    2. Approximate Semantic Matches
    3. Dataset-Specific Unusable Features
    """
    
    # 1. Direct Semantic Matches (Identical underlying physical quantities, exact or trivial linear scaling)
    direct_matches = [
        {
            "unsw_feature": "dur",
            "cicids_feature": "Flow Duration",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "seconds",
            "unit_cicids": "microseconds",
            "transformation_required": "Multiply UNSW 'dur' by 1e6 (or divide CICIDS by 1e6) to align seconds to microseconds",
            "decision": "INCLUDE",
            "justification": "Both quantify the total duration of the bidirectional network flow from initial SYN/packet to flow termination."
        },
        {
            "unsw_feature": "spkts",
            "cicids_feature": "Total Fwd Packets",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "packet count",
            "unit_cicids": "packet count",
            "transformation_required": "None (identical integer count)",
            "decision": "INCLUDE",
            "justification": "Exact count of packets transmitted from source/initiator to destination/responder."
        },
        {
            "unsw_feature": "dpkts",
            "cicids_feature": "Total Backward Packets",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "packet count",
            "unit_cicids": "packet count",
            "transformation_required": "None (identical integer count)",
            "decision": "INCLUDE",
            "justification": "Exact count of packets transmitted from destination/responder back to source/initiator."
        },
        {
            "unsw_feature": "sbytes",
            "cicids_feature": "Total Length of Fwd Packets",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "bytes",
            "unit_cicids": "bytes",
            "transformation_required": "None (identical byte volume)",
            "decision": "INCLUDE",
            "justification": "Total cumulative payload and packet length transmitted in the forward direction."
        },
        {
            "unsw_feature": "dbytes",
            "cicids_feature": "Total Length of Bwd Packets",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "bytes",
            "unit_cicids": "bytes",
            "transformation_required": "None (identical byte volume)",
            "decision": "INCLUDE",
            "justification": "Total cumulative payload and packet length transmitted in the backward direction."
        },
        {
            "unsw_feature": "smean",
            "cicids_feature": "Fwd Packet Length Mean",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "bytes",
            "unit_cicids": "bytes",
            "transformation_required": "None (identical mean byte calculation: sbytes / spkts)",
            "decision": "INCLUDE",
            "justification": "Arithmetic mean of forward packet sizes."
        },
        {
            "unsw_feature": "dmean",
            "cicids_feature": "Bwd Packet Length Mean",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "bytes",
            "unit_cicids": "bytes",
            "transformation_required": "None (identical mean byte calculation: dbytes / dpkts)",
            "decision": "INCLUDE",
            "justification": "Arithmetic mean of backward packet sizes."
        },
        {
            "unsw_feature": "rate",
            "cicids_feature": "Flow Packets/s",
            "mapping_type": "Direct Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "packets/sec",
            "unit_cicids": "packets/sec",
            "transformation_required": "None (both represent (spkts + dpkts) / duration)",
            "decision": "INCLUDE",
            "justification": "Aggregate packet transmission rate per second across the bidirectional flow."
        }
    ]

    # 2. Approximate Semantic Matches (Related concept, but differ in extractor aggregation logic or windowing)
    approximate_matches = [
        {
            "unsw_feature": "sinpkt",
            "cicids_feature": "Fwd IAT Mean",
            "mapping_type": "Approximate Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "milliseconds",
            "unit_cicids": "microseconds",
            "transformation_required": "Multiply UNSW 'sinpkt' by 1000 to convert ms to microseconds",
            "decision": "INCLUDE_WITH_RESERVATION",
            "justification": "Both compute mean inter-arrival time of forward packets, though Argus (UNSW) and CICFlowMeter (CICIDS) use slightly different timestamp precision and subflow reset thresholds."
        },
        {
            "unsw_feature": "dinpkt",
            "cicids_feature": "Bwd IAT Mean",
            "mapping_type": "Approximate Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "milliseconds",
            "unit_cicids": "microseconds",
            "transformation_required": "Multiply UNSW 'dinpkt' by 1000 to convert ms to microseconds",
            "decision": "INCLUDE_WITH_RESERVATION",
            "justification": "Both compute mean inter-arrival time of backward packets with scale discrepancy (ms vs us)."
        },
        {
            "unsw_feature": "swin",
            "cicids_feature": "Init_Win_bytes_forward",
            "mapping_type": "Approximate Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "bytes / TCP window scale",
            "unit_cicids": "bytes",
            "transformation_required": "Standardization required due to differences in TCP window scaling multiplier handling",
            "decision": "INCLUDE_WITH_RESERVATION",
            "justification": "Both capture initial TCP advertising window buffer size in forward SYN/handshake packets, but handling of window scale option differs between Bro and CICFlowMeter."
        },
        {
            "unsw_feature": "dwin",
            "cicids_feature": "Init_Win_bytes_backward",
            "mapping_type": "Approximate Semantic Match",
            "semantics_comparable": True,
            "unit_unsw": "bytes / TCP window scale",
            "unit_cicids": "bytes",
            "transformation_required": "Standardization required due to differences in TCP window scaling multiplier handling",
            "decision": "INCLUDE_WITH_RESERVATION",
            "justification": "Both capture initial TCP advertising window buffer size in backward SYN-ACK handshake packets."
        }
    ]

    # 3. UNSW-NB15 Excluded Features (No genuine counterpart in CICIDS2017)
    unsw_excluded = [
        {"feature": "proto", "reason": "Categorical network layer protocol extracted via Bro (tcp, udp, arp, ospf). CICIDS2017 partition only contains TCP/UDP without explicit categorical protocol column."},
        {"feature": "service", "reason": "Application service parsed via Bro/Zeek state machine (http, ftp, smtp, ssh, dns). Omitted in CICIDS2017 flow generator."},
        {"feature": "state", "reason": "TCP connection finite state machine indicators (CON, FIN, INT, REQ, RST) generated by Bro. Not captured by CICFlowMeter."},
        {"feature": "sttl", "reason": "Source IP Time-To-Live (TTL) header field. Omitted by CICFlowMeter."},
        {"feature": "dttl", "reason": "Destination IP Time-To-Live (TTL) header field. Omitted by CICFlowMeter."},
        {"feature": "sload", "reason": "Source bits per second. Incompatible with CICIDS which only provides aggregate Flow Bytes/s."},
        {"feature": "dload", "reason": "Destination bits per second. Incompatible with CICIDS which only provides aggregate Flow Bytes/s."},
        {"feature": "sloss", "reason": "Source packet loss / retransmission count computed by Bro. Not available in CICIDS2017."},
        {"feature": "dloss", "reason": "Destination packet loss / retransmission count computed by Bro. Not available in CICIDS2017."},
        {"feature": "sjit", "reason": "Source packet transit jitter in ms. Omitted in CICIDS2017."},
        {"feature": "djit", "reason": "Destination packet transit jitter in ms. Omitted in CICIDS2017."},
        {"feature": "stcpb", "reason": "Raw 32-bit source TCP base sequence number. Excluded as arbitrary integer identifier."},
        {"feature": "dtcpb", "reason": "Raw 32-bit destination TCP base sequence number. Excluded as arbitrary integer identifier."},
        {"feature": "tcprtt", "reason": "TCP handshake round-trip time. Omitted in CICIDS2017 flow statistics."},
        {"feature": "synack", "reason": "SYN to SYN-ACK delta time. Omitted in CICIDS2017 flow statistics."},
        {"feature": "ackdat", "reason": "SYN-ACK to ACK delta time. Omitted in CICIDS2017 flow statistics."},
        {"feature": "trans_depth", "reason": "HTTP request pipeline depth. Omitted in CICIDS2017."},
        {"feature": "response_body_len", "reason": "HTTP response content length in bytes. Omitted in CICIDS2017."},
        {"feature": "ct_srv_src", "reason": "100-connection temporal sliding-window neighborhood counter. CICFlowMeter only computes isolated flow statistics."},
        {"feature": "ct_state_ttl", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "ct_dst_ltm", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "ct_src_dport_ltm", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "ct_dst_sport_ltm", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "ct_dst_src_ltm", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "is_ftp_login", "reason": "Application layer authentication flag. Absent in CICIDS2017."},
        {"feature": "ct_ftp_cmd", "reason": "Application layer command counter. Absent in CICIDS2017."},
        {"feature": "ct_flw_http_mthd", "reason": "HTTP method counter. Absent in CICIDS2017."},
        {"feature": "ct_src_ltm", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "ct_srv_dst", "reason": "100-connection temporal sliding-window neighborhood counter. Absent in CICIDS2017."},
        {"feature": "is_sm_ips_ports", "reason": "Source/destination IP/port equality binary indicator. Absent in CICIDS2017."}
    ]

    # 4. CICIDS2017 Excluded Features (No genuine counterpart in UNSW-NB15)
    cicids_excluded = [
        {"feature": "Destination Port", "reason": "Port number is excluded to avoid arbitrary categorical bias across network environments."},
        {"feature": "Fwd Packet Length Max", "reason": "Extreme forward packet length. UNSW only provides mean packet length (smean)."},
        {"feature": "Fwd Packet Length Min", "reason": "Extreme forward packet length. Absent in UNSW."},
        {"feature": "Fwd Packet Length Std", "reason": "Forward packet length standard deviation. Absent in UNSW."},
        {"feature": "Bwd Packet Length Max", "reason": "Extreme backward packet length. Absent in UNSW."},
        {"feature": "Bwd Packet Length Min", "reason": "Extreme backward packet length. Absent in UNSW."},
        {"feature": "Bwd Packet Length Std", "reason": "Backward packet length standard deviation. Absent in UNSW."},
        {"feature": "Flow Bytes/s", "reason": "Aggregate flow throughput in bytes/sec. UNSW only records directional load in bits/sec (sload, dload)."},
        {"feature": "Flow IAT Mean", "reason": "Aggregate bidirectional IAT. UNSW only computes directional inter-packet times (sinpkt, dinpkt)."},
        {"feature": "Flow IAT Std", "reason": "Bidirectional IAT standard deviation. Absent in UNSW."},
        {"feature": "Flow IAT Max", "reason": "Maximum bidirectional IAT. Absent in UNSW."},
        {"feature": "Flow IAT Min", "reason": "Minimum bidirectional IAT. Absent in UNSW."},
        {"feature": "Fwd IAT Total", "reason": "Cumulative forward IAT. Absent in UNSW."},
        {"feature": "Fwd IAT Std", "reason": "Forward IAT standard deviation. Absent in UNSW."},
        {"feature": "Fwd IAT Max", "reason": "Maximum forward IAT. Absent in UNSW."},
        {"feature": "Fwd IAT Min", "reason": "Minimum forward IAT. Absent in UNSW."},
        {"feature": "Bwd IAT Total", "reason": "Cumulative backward IAT. Absent in UNSW."},
        {"feature": "Bwd IAT Std", "reason": "Backward IAT standard deviation. Absent in UNSW."},
        {"feature": "Bwd IAT Max", "reason": "Maximum backward IAT. Absent in UNSW."},
        {"feature": "Bwd IAT Min", "reason": "Minimum backward IAT. Absent in UNSW."},
        {"feature": "Fwd PSH Flags", "reason": "Forward PSH flag counter. UNSW does not provide per-flag counters."},
        {"feature": "Fwd Header Length", "reason": "Forward IP/TCP header size. Absent in UNSW."},
        {"feature": "Bwd Header Length", "reason": "Backward IP/TCP header size. Absent in UNSW."},
        {"feature": "Fwd Packets/s", "reason": "Directional forward packet rate. UNSW only records aggregate rate."},
        {"feature": "Bwd Packets/s", "reason": "Directional backward packet rate. UNSW only records aggregate rate."},
        {"feature": "Min Packet Length", "reason": "Minimum flow packet length. Absent in UNSW."},
        {"feature": "Max Packet Length", "reason": "Maximum flow packet length. Absent in UNSW."},
        {"feature": "Packet Length Mean", "reason": "Flow-wide mean packet length. UNSW splits directional means (smean, dmean)."},
        {"feature": "Packet Length Std", "reason": "Flow-wide packet length standard deviation. Absent in UNSW."},
        {"feature": "Packet Length Variance", "reason": "Flow-wide packet length variance. Absent in UNSW."},
        {"feature": "FIN Flag Count", "reason": "Discrete FIN flag count. UNSW represents flags implicitly in Bro connection state."},
        {"feature": "SYN Flag Count", "reason": "Discrete SYN flag count. Absent in UNSW."},
        {"feature": "RST Flag Count", "reason": "Discrete RST flag count. Absent in UNSW."},
        {"feature": "PSH Flag Count", "reason": "Discrete PSH flag count. Absent in UNSW."},
        {"feature": "ACK Flag Count", "reason": "Discrete ACK flag count. Absent in UNSW."},
        {"feature": "URG Flag Count", "reason": "Discrete URG flag count. Absent in UNSW."},
        {"feature": "ECE Flag Count", "reason": "Discrete ECE flag count. Absent in UNSW."},
        {"feature": "Down/Up Ratio", "reason": "Download/upload ratio. Absent in UNSW."},
        {"feature": "Average Packet Size", "reason": "Average packet size across bidirectional flow. Absent in UNSW."},
        {"feature": "Avg Fwd Segment Size", "reason": "Duplicate alias of Fwd Packet Length Mean."},
        {"feature": "Avg Bwd Segment Size", "reason": "Duplicate alias of Bwd Packet Length Mean."},
        {"feature": "Fwd Header Length.1", "reason": "Duplicate header column."},
        {"feature": "Subflow Fwd Packets", "reason": "Subflow partition statistics. Absent in UNSW."},
        {"feature": "Subflow Fwd Bytes", "reason": "Subflow partition statistics. Absent in UNSW."},
        {"feature": "Subflow Bwd Packets", "reason": "Subflow partition statistics. Absent in UNSW."},
        {"feature": "Subflow Bwd Bytes", "reason": "Subflow partition statistics. Absent in UNSW."},
        {"feature": "act_data_pkt_fwd", "reason": "Count of forward packets with payload. Absent in UNSW."},
        {"feature": "min_seg_size_forward", "reason": "Minimum forward TCP segment size. Absent in UNSW."},
        {"feature": "Active Mean", "reason": "Active timer mean. Absent in UNSW."},
        {"feature": "Active Std", "reason": "Active timer standard deviation. Absent in UNSW."},
        {"feature": "Active Max", "reason": "Active timer maximum. Absent in UNSW."},
        {"feature": "Active Min", "reason": "Active timer minimum. Absent in UNSW."},
        {"feature": "Idle Mean", "reason": "Idle timer mean. Absent in UNSW."},
        {"feature": "Idle Std", "reason": "Idle timer standard deviation. Absent in UNSW."},
        {"feature": "Idle Max", "reason": "Idle timer maximum. Absent in UNSW."},
        {"feature": "Idle Min", "reason": "Idle timer minimum. Absent in UNSW."}
    ]

    return direct_matches, approximate_matches, unsw_excluded, cicids_excluded


# ---------------------------------------------------------------------------
# Main Execution & Reporting
# ---------------------------------------------------------------------------
def main():
    print("=" * 80)
    print("AEGISAI OFFLINE RESEARCH: CROSS-DATASET FEATURE COMPATIBILITY ANALYSIS")
    print("=" * 80)

    unsw_count = len(UNSW_FEATURES_METADATA)
    cicids_count = len(CICIDS_FEATURES_METADATA)

    direct_matches, approx_matches, unsw_excluded, cicids_excluded = perform_semantic_mapping_analysis()

    n_direct = len(direct_matches)
    n_approx = len(approx_matches)
    n_unsw_unusable = len(unsw_excluded)
    n_cicids_unusable = len(cicids_excluded)
    proposed_direct_count = n_direct
    proposed_expanded_count = n_direct + n_approx

    # Build Proposed Common Feature Sets
    direct_common_features = [
        {
            "canonical_name": m["unsw_feature"],
            "unsw_name": m["unsw_feature"],
            "cicids_name": m["cicids_feature"],
            "unit": m["unit_unsw"],
            "transformation": m["transformation_required"]
        }
        for m in direct_matches
    ]

    expanded_common_features = direct_common_features + [
        {
            "canonical_name": m["unsw_feature"],
            "unsw_name": m["unsw_feature"],
            "cicids_name": m["cicids_feature"],
            "unit": m["unit_unsw"],
            "transformation": m["transformation_required"]
        }
        for m in approx_matches
    ]

    # Scientific Verdict & Recommendation
    scientific_feasibility = True
    verdict_summary = "Cross-dataset evaluation is technically feasible with a restricted 8-to-12 basic flow feature subset, but comes with significant scientific limitations."
    final_recommendation = (
        "Cross-dataset evaluation is feasible on a restricted 8-feature core (or 12-feature extended) common flow representation. "
        "However, cross-dataset transfer will experience substantial domain shift and performance degradation because >70% of "
        "predictive features in UNSW-NB15 (connection neighborhood counters, Bro TCP state machines) and >80% of features in "
        "CICIDS2017 (statistical dispersion, flag counts, active/idle timers) have no counterpart in the other dataset."
    )

    limitations = [
        "Massive Information Reduction: Restricting UNSW-NB15 from 42 features to 8 features discards 81.0% of its feature space, notably the 10 sliding-window connection counters (ct_*) that capture scan/DoS neighborhood dynamics.",
        "Extractor-Specific Semantic Divergence: UNSW-NB15 was generated via Argus and Bro/Zeek network analyzers, whereas CICIDS2017 was generated via CICFlowMeter. Their internal state machine heuristics, timeout definitions, and jitter estimators differ.",
        "Unit & Scale Discrepancies: Duration (seconds vs microseconds) and IAT (milliseconds vs microseconds) require strict mathematical scaling prior to model ingestion to prevent artificial feature magnitude artifacts.",
        "Attack Vector Discrepancy: UNSW-NB15 includes sophisticated evasion, shellcode, and backdoors, whereas CICIDS2017 focuses heavily on volumetric DoS and port scans. Models trained on basic flow features may not generalize across differing attack mechanisms."
    ]

    # Save to JSON Artifact
    output_data = {
        "analysis_metadata": {
            "unsw_total_features": unsw_count,
            "cicids_total_features": cicids_count,
            "direct_semantic_matches_count": n_direct,
            "approximate_semantic_matches_count": n_approx,
            "unsw_excluded_features_count": n_unsw_unusable,
            "cicids_excluded_features_count": n_cicids_unusable,
            "proposed_direct_feature_count": proposed_direct_count,
            "proposed_expanded_feature_count": proposed_expanded_count
        },
        "recommendation": {
            "verdict": verdict_summary,
            "detailed_recommendation": final_recommendation,
            "is_feasible": scientific_feasibility
        },
        "direct_semantic_matches": direct_matches,
        "approximate_semantic_matches": approx_matches,
        "proposed_common_feature_subset_direct_8": direct_common_features,
        "proposed_common_feature_subset_expanded_12": expanded_common_features,
        "unsw_excluded_features": unsw_excluded,
        "cicids_excluded_features": cicids_excluded,
        "scientific_limitations_and_warnings": limitations
    }

    with open(OUTPUT_JSON_PATH, "w") as f:
        json.dump(output_data, f, indent=4)
    print(f"\n[Artifact Saved] Compatibility Analysis JSON -> {OUTPUT_JSON_PATH}")

    # Terminal Report Output
    print("\n" + "=" * 80)
    print("CROSS-DATASET FEATURE COMPATIBILITY REPORT")
    print("=" * 80)
    print(f"A. Number of UNSW-NB15 features:        {unsw_count}")
    print(f"B. Number of CICIDS2017 features:       {cicids_count}")
    print(f"C. Number of Direct Semantic Matches:   {n_direct}")
    print(f"D. Number of Approximate Matches:       {n_approx}")
    print(f"E. Number of Unusable / Excluded Feats: {n_unsw_unusable} (UNSW) / {n_cicids_unusable} (CICIDS)")
    print(f"F. Proposed Common Feature Count:       {proposed_direct_count} (Direct) | {proposed_expanded_count} (Direct + Approx)")
    print("-" * 80)
    print("G. Final Recommendation:")
    print(f"   {final_recommendation}")
    print("=" * 80)

    print("\n--- DIRECT SEMANTIC MATCHES (8 FEATURES) ---")
    for idx, m in enumerate(direct_matches, 1):
        print(f"  {idx:02d}. UNSW: {m['unsw_feature']:<10} <---> CICIDS: {m['cicids_feature']:<30} | Scale: {m['transformation_required']}")

    print("\n--- APPROXIMATE SEMANTIC MATCHES (4 FEATURES) ---")
    for idx, m in enumerate(approx_matches, 1):
        print(f"  {idx:02d}. UNSW: {m['unsw_feature']:<10} <---> CICIDS: {m['cicids_feature']:<30} | Scale: {m['transformation_required']}")

    print("\n--- KEY SCIENTIFIC LIMITATIONS & WARNINGS ---")
    for idx, lim in enumerate(limitations, 1):
        print(f"  [{idx}] {lim}")
    print("=" * 80)


if __name__ == "__main__":
    main()
