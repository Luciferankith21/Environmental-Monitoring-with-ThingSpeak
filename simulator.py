"""Virtual environmental sensors -> local CSV backup -> ThingSpeak cloud."""
import argparse
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from config import CHANNEL_ID, WRITE_API_KEY, WRITE_URL, CSV_PATH

def generate_reading(step: int) -> dict:
    """Generate plausible changing readings for demonstration, not real measurements."""
    t = step * 20.0
    temp = 27.0 + 4.0 * np.sin(t / 420.0) + np.random.normal(0, 0.35)
    humidity = 62.0 - 0.75 * (temp - 27.0) + np.random.normal(0, 1.2)
    pressure = 1012.0 + 3.0 * np.sin(t / 900.0) + np.random.normal(0, 0.45)
    aqi = 45.0 + 12.0 * abs(np.sin(t / 260.0)) + np.random.normal(0, 3.0)
    light = max(0.0, 450.0 + 300.0 * np.sin(t / 700.0) + np.random.normal(0, 25.0))

    # Rare synthetic event to demonstrate anomaly detection in the dashboard.
    if step > 0 and step % 37 == 0:
        temp += 7.0
        aqi += 75.0

    return {
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "temperature": round(float(temp), 2),
        "humidity": round(float(np.clip(humidity, 15, 95)), 2),
        "pressure": round(float(pressure), 2),
        "aqi": round(float(np.clip(aqi, 0, 300)), 2),
        "light": round(float(light), 2),
    }

def save_local(row: dict) -> None:
    Path("data").mkdir(exist_ok=True)
    df = pd.DataFrame([row])
    write_header = not Path(CSV_PATH).exists()
    df.to_csv(CSV_PATH, mode="a", header=write_header, index=False)

def upload_to_thingspeak(row: dict) -> bool:
    if not CHANNEL_ID or not WRITE_API_KEY:
        print("ThingSpeak credentials missing: saved locally only.")
        return False

    payload = {
        "api_key": WRITE_API_KEY,
        "field1": row["temperature"],
        "field2": row["humidity"],
        "field3": row["pressure"],
        "field4": row["aqi"],
        "field5": row["light"],
    }
    try:
        response = requests.post(WRITE_URL, data=payload, timeout=15)
        response.raise_for_status()
        body = response.json()
        if body.get("entry_id"):
            print(f"Uploaded to ThingSpeak. Entry ID: {body['entry_id']}")
            return True
        print("ThingSpeak rejected the update (entry_id=0). Check API key and update interval.")
    except requests.RequestException as exc:
        print(f"Cloud upload error: {exc}")
    except ValueError:
        print(f"Unexpected ThingSpeak response: {response.text}")
    return False

def main():
    parser = argparse.ArgumentParser(description="Simulated environmental IoT sensor")
    parser.add_argument("--count", type=int, default=0, help="Number of readings; 0 runs continuously")
    parser.add_argument("--interval", type=int, default=20, help="Seconds between readings (free ThingSpeak: at least 15)")
    args = parser.parse_args()

    if args.interval < 15:
        raise SystemExit("Use an interval of at least 15 seconds for a free ThingSpeak channel.")

    print("Starting virtual environmental sensors. Press Ctrl+C to stop.")
    step = 0
    try:
        while args.count == 0 or step < args.count:
            row = generate_reading(step)
            save_local(row)
            print(
                f'{row["created_at"]} | Temp={row["temperature"]} C | '
                f'Humidity={row["humidity"]}% | Pressure={row["pressure"]} hPa | '
                f'AQI={row["aqi"]} | Light={row["light"]} lux'
            )
            upload_to_thingspeak(row)
            step += 1
            if args.count == 0 or step < args.count:
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nSimulator stopped.")

if __name__ == "__main__":
    main()
