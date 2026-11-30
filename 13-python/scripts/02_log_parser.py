#!/usr/bin/env python3
"""
PulseHealth Log Parser
Reads application logs, extracts errors, and writes a summary report.
"""

import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
LOG_FILE = HERE / "sample_app.log"
OUTPUT_FILE = HERE / "error_report.txt"


def parse_log_line(line: str) -> dict | None:
    """Split one log line into its parts. Returns None if the line is malformed."""
    parts = line.strip().split()
    if len(parts) < 5:
        return None
    return {
        "date": parts[0],
        "time": parts[1],
        "level": parts[2],
        "host": parts[3],
        "message": " ".join(parts[4:]),
    }


def parse_log_file(path: Path) -> list:
    """Read the log file and return every valid line as a dictionary."""
    if not path.exists():
        print(f"Error: log file not found at {path}")
        sys.exit(1)

    entries = []
    with open(path, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            entry = parse_log_line(line)
            if entry:
                entry["line_number"] = line_number
                entries.append(entry)
    return entries


def extract_errors(entries: list) -> list:
    """Keep only the ERROR lines."""
    return [e for e in entries if e["level"] == "ERROR"]


def write_error_report(errors: list, path: Path) -> None:
    """Write the errors to a text file."""
    with open(path, "w", encoding="utf-8") as f:
        f.write("PulseHealth Error Report\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total errors found: {len(errors)}\n")
        f.write("=" * 60 + "\n\n")
        for e in errors:
            f.write(f"[Line {e['line_number']}] {e['date']} {e['time']}\n")
            f.write(f"Host:    {e['host']}\n")
            f.write(f"Message: {e['message']}\n")
            f.write("-" * 40 + "\n")


if __name__ == "__main__":
    entries = parse_log_file(LOG_FILE)
    print(f"Total log entries: {len(entries)}")

    errors = extract_errors(entries)
    print(f"Errors found: {len(errors)}")

    write_error_report(errors, OUTPUT_FILE)
    print(f"Report written to: {OUTPUT_FILE.name}")

    print("\nError summary:")
    for e in errors:
        print(f"  [{e['time']}] {e['host']}: {e['message']}")
