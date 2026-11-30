#!/usr/bin/env python3
"""
PulseHealth Service Inventory Reporter
Reads a JSON inventory file and reports on service health.
Exits with code 1 if any service is not fully healthy, so a pipeline can fail on it.
"""

import json
import sys
from pathlib import Path

INVENTORY_FILE = Path(__file__).parent / "inventory.json"


def load_inventory(path: Path) -> dict:
    """Read the JSON file and turn it into a Python dictionary."""
    if not path.exists():
        print(f"Inventory file not found: {path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_service_health(service: dict) -> str:
    """Healthy if every replica is up, degraded if some are, down if none are."""
    total = service["replicas"]
    healthy = service["healthy_replicas"]
    if healthy == total:
        return "healthy"
    elif healthy > 0:
        return "degraded"
    return "down"


def generate_inventory_report(inventory: dict) -> int:
    """Print the report. Return 1 if anything is unhealthy, otherwise 0."""
    print("=" * 60)
    print(f"PulseHealth Service Inventory: {inventory['environment'].upper()}")
    print(f"Last updated: {inventory['last_updated']}")
    print("=" * 60)

    counts = {"healthy": 0, "degraded": 0, "down": 0}
    labels = {"healthy": "[ OK ]", "degraded": "[WARN]", "down": "[DOWN]"}

    for service in inventory.get("services", []):
        status = check_service_health(service)
        counts[status] += 1
        print(f"\n{labels[status]} {service['name']} v{service['version']}")
        print(f"       Replicas:   {service['healthy_replicas']}/{service['replicas']} healthy")
        print(f"       Depends on: {', '.join(service['dependencies'])}")

    print("\n" + "=" * 60)
    print(f"Summary: {counts['healthy']} healthy, {counts['degraded']} degraded, {counts['down']} down")

    if counts["degraded"] or counts["down"]:
        print("Warning: one or more services are not fully healthy.")
        return 1
    return 0


if __name__ == "__main__":
    inventory = load_inventory(INVENTORY_FILE)
    sys.exit(generate_inventory_report(inventory))
