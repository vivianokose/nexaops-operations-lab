#!/usr/bin/env python3
"""
PulseHealth Server Inventory CSV Reader
Reads a CSV inventory and prints a table with totals per environment.
"""

import csv
from collections import defaultdict
from pathlib import Path

CSV_FILE = Path(__file__).parent / "servers.csv"


def read_csv_inventory(path: Path) -> list:
    """Read each row as a dictionary. Convert the number columns from text to int."""
    servers = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["cpu_cores"] = int(row["cpu_cores"])
            row["ram_gb"] = int(row["ram_gb"])
            row["disk_gb"] = int(row["disk_gb"])
            servers.append(row)
    return servers


def summarise_by_environment(servers: list) -> dict:
    """Add up servers, CPU, RAM and disk for each environment."""
    summary = defaultdict(lambda: {"count": 0, "cpu": 0, "ram": 0, "disk": 0})
    for s in servers:
        env = summary[s["environment"]]
        env["count"] += 1
        env["cpu"] += s["cpu_cores"]
        env["ram"] += s["ram_gb"]
        env["disk"] += s["disk_gb"]
    return dict(summary)


if __name__ == "__main__":
    servers = read_csv_inventory(CSV_FILE)

    print("=" * 90)
    print("PulseHealth Server Inventory Report")
    print("=" * 90)
    print(f"{'Hostname':<25} {'Env':<12} {'OS':<16} {'CPU':>4} {'RAM':>6} {'Disk':>7}  Owner")
    print("-" * 90)
    for s in servers:
        print(f"{s['hostname']:<25} {s['environment']:<12} {s['os']:<16} "
              f"{s['cpu_cores']:>4} {s['ram_gb']:>4}GB {s['disk_gb']:>5}GB  {s['owner']}")

    print("\nTotals by environment:")
    print(f"{'Environment':<14} {'Servers':>8} {'CPU':>6} {'RAM':>8} {'Disk':>9}")
    print("-" * 49)
    for env, d in sorted(summarise_by_environment(servers).items()):
        print(f"{env:<14} {d['count']:>8} {d['cpu']:>6} {d['ram']:>6}GB {d['disk']:>7}GB")
