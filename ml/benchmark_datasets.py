"""
Benchmark Dataset Adapters for AegisAI
Provides mapping specifications and loading helpers for standard cybersecurity datasets
including UNSW-NB15, CICIDS2017, TON_IoT, and BoT-IoT.
"""

BENCHMARK_SCHEMAS = {
    "SYNTHETIC": {
        "description": "AegisAI Built-in Network Flow Dataset with realistic overlap and 5% noise",
        "file_name": "synthetic_traffic.csv",
        "packet_size_col": "packet_size",
        "protocol_col": "protocol",
        "duration_col": "duration",
        "frequency_col": "frequency",
        "label_col": "label",
        "binary_mapping": {0: 0, 1: 1}
    },
    "UNSW_NB15": {
        "description": "UNSW-NB15 Network Intrusion Dataset (Australian Centre for Cyber Security)",
        "file_name": "UNSW_NB15_testing-set.csv",
        "packet_size_col": "sbytes",
        "protocol_col": "proto",
        "duration_col": "dur",
        "frequency_col": "ct_srv_src",
        "label_col": "label",
        "attack_cat_col": "attack_cat",
        "binary_mapping": {0: 0, 1: 1}
    },
    "CICIDS2017": {
        "description": "Canadian Institute for Cybersecurity Intrusion Detection Dataset",
        "file_name": "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv",
        "packet_size_col": "Total Length of Fwd Packets",
        "protocol_col": "Protocol",
        "duration_col": "Flow Duration",
        "frequency_col": "Flow Packets/s",
        "label_col": "Label",
        "binary_mapping": {"BENIGN": 0, "DDoS": 1, "PortScan": 1, "Bot": 1}
    },
    "TON_IOT": {
        "description": "ToN_IoT Network Telemetry and Sensor Dataset",
        "file_name": "Train_Test_Network.csv",
        "packet_size_col": "src_bytes",
        "protocol_col": "proto",
        "duration_col": "duration",
        "frequency_col": "missed_bytes",
        "label_col": "label",
        "binary_mapping": {0: 0, 1: 1}
    },
    "BOT_IOT": {
        "description": "BoT-IoT Smart Home and Industrial IoT Attack Dataset",
        "file_name": "UNSW_2018_IoT_Botnet_Final_10_Best.csv",
        "packet_size_col": "bytes",
        "protocol_col": "proto",
        "duration_col": "dur",
        "frequency_col": "rate",
        "label_col": "attack",
        "binary_mapping": {0: 0, 1: 1}
    }
}

def get_supported_datasets():
    """Returns a summary of supported benchmark datasets for academic documentation."""
    return [
        {
            "id": k,
            "description": v["description"],
            "features_mapped": [v["packet_size_col"], v["protocol_col"], v["duration_col"], v["frequency_col"]]
        }
        for k, v in BENCHMARK_SCHEMAS.items()
    ]