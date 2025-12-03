#!/usr/bin/env python3
import json
import os
import time
from datetime import datetime

import requests

API_URL = os.getenv("SSA_API_URL", "http://localhost:8000")
SOURCE_ID = os.getenv("SSA_SENSOR_ID", "sensor-001")


def send_measurement_once():
    payload = {
        "source_id": SOURCE_ID,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "payload": {
            "az_deg": 180.0,
            "el_deg": 45.0,
            "snr_db": 32.5,
            "note": "synthetic measurement from example agent",
        },
    }
    url = f"{API_URL}/measurements"
    resp = requests.post(url, json=payload, timeout=5)
    print(f"[sensor-agent] POST {url} -> {resp.status_code}")
    try:
        print(json.dumps(resp.json(), indent=2))
    except Exception:  # noqa: BLE001
        print(resp.text)


def main():
    interval = float(os.getenv("SSA_SENSOR_INTERVAL", "30"))
    print(f"[sensor-agent] Starting, sending measurements every {interval} s to {API_URL}.")
    while True:
        try:
            send_measurement_once()
        except Exception as exc:  # noqa: BLE001
            print(f"[sensor-agent] Error: {exc}")
        time.sleep(interval)


if __name__ == "__main__":
    main()
