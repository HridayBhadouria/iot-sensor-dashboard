"""Pretend to be a fleet of IoT devices posting readings to the API.

Lets you see the dashboard update without any real hardware:

    python -m app.simulator --devices 3 --interval 2
"""

from __future__ import annotations

import argparse
import random
import time

import httpx

SENSORS = [
    ("temperature", "C", 5, 35),
    ("humidity", "%", 20, 80),
    ("soil_moisture", "%", 25, 95),
]


def random_reading(device_id: str) -> dict:
    sensor, unit, low, high = random.choice(SENSORS)
    # ~15% of the time push a value out of range so alerts actually fire.
    if random.random() < 0.15:
        value = random.choice([low - random.uniform(1, 5), high + random.uniform(1, 5)])
    else:
        value = random.uniform(low, high)
    return {"device_id": device_id, "sensor": sensor, "value": round(value, 2), "unit": unit}


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate IoT sensor traffic.")
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--devices", type=int, default=3)
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()

    devices = [f"greenhouse-{i + 1}" for i in range(args.devices)]
    print(f"Posting readings for {devices} every {args.interval}s. Ctrl+C to stop.")

    with httpx.Client(base_url=args.url, timeout=5.0) as client:
        try:
            while True:
                reading = random_reading(random.choice(devices))
                try:
                    resp = client.post("/api/readings", json=reading)
                    flag = " ALERT" if resp.json().get("alert") else ""
                    print(f"sent {reading['device_id']:<12} {reading['sensor']:<13} {reading['value']}{flag}")
                except httpx.HTTPError as exc:
                    print(f"could not reach API: {exc}")
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nstopped.")


if __name__ == "__main__":
    main()
