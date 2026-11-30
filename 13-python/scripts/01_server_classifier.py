#!/usr/bin/env python3
"""
PulseHealth Server Resource Classifier
Classifies servers by resource allocation and generates a status report.
"""

servers = [
    {"name": "pulsehealth-api-01",  "cpu_cores": 4, "ram_gb": 8,  "disk_gb": 100, "env": "production"},
    {"name": "pulsehealth-api-02",  "cpu_cores": 4, "ram_gb": 8,  "disk_gb": 100, "env": "production"},
    {"name": "pulsehealth-db-01",   "cpu_cores": 8, "ram_gb": 32, "disk_gb": 500, "env": "production"},
    {"name": "pulsehealth-dev-01",  "cpu_cores": 2, "ram_gb": 4,  "disk_gb": 50,  "env": "dev"},
    {"name": "pulsehealth-test-01", "cpu_cores": 2, "ram_gb": 4,  "disk_gb": 50,  "env": "staging"},
]

PROD_MIN_RAM_GB = 8
PROD_MIN_CPU = 4


def classify_server(server: dict) -> str:
    """Classify a server as compliant, underpowered, or non-prod."""
    if server["env"] != "production":
        return "non-prod"
    if server["ram_gb"] >= PROD_MIN_RAM_GB and server["cpu_cores"] >= PROD_MIN_CPU:
        return "compliant"
    return "underpowered"


def generate_report(servers: list) -> dict:
    """Count each status and build one line per server."""
    report = {"total": len(servers), "compliant": 0, "underpowered": 0, "non_prod": 0, "servers": []}

    for server in servers:
        status = classify_server(server)

        if status == "compliant":
            report["compliant"] += 1
        elif status == "underpowered":
            report["underpowered"] += 1
        else:
            report["non_prod"] += 1

        report["servers"].append({
            "name": server["name"],
            "env": server["env"],
            "status": status,
            "spec": f"{server['cpu_cores']} vCPU / {server['ram_gb']}GB RAM / {server['disk_gb']}GB disk",
        })

    return report


if __name__ == "__main__":
    report = generate_report(servers)

    print("=" * 60)
    print("PulseHealth Server Compliance Report")
    print("=" * 60)
    print(f"Total servers:    {report['total']}")
    print(f"Compliant:        {report['compliant']}")
    print(f"Underpowered:     {report['underpowered']}")
    print(f"Non-production:   {report['non_prod']}")
    print()
    print(f"{'Name':<30} {'Env':<12} {'Status':<14} Spec")
    print("-" * 80)
    for s in report["servers"]:
        print(f"{s['name']:<30} {s['env']:<12} {s['status']:<14} {s['spec']}")
