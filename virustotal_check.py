
import os
import hashlib
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("VIRUSTOTAL_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "VIRUSTOTAL_API_KEY is missing. "
        "Set it in your local .env file."
    )


def get_file_hash(filepath):
    with open(filepath, "rb") as f:
        file_bytes = f.read()
    return hashlib.sha256(file_bytes).hexdigest()


file_hash = get_file_hash("eicar.com")
print("SHA-256 hash:", file_hash)

url = f"https://www.virustotal.com/api/v3/files/{file_hash}"
headers = {"x-apikey": API_KEY}

response = requests.get(url, headers=headers, timeout=30)

if response.status_code == 200:
    result = response.json()
    stats = result["data"]["attributes"]["last_analysis_stats"]

    print("\nDetection Results:")
    print("  Malicious :", stats["malicious"])
    print("  Suspicious:", stats["suspicious"])
    print("  Undetected:", stats["undetected"])
    print("  Harmless  :", stats["harmless"])
else:
    print("Error:", response.status_code)
    print(response.text)
