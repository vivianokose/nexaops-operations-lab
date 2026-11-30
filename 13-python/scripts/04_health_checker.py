#!/usr/bin/env python3
"""
PulseHealth External Health Checker
Calls a list of web endpoints and reports which are healthy.
Exits with code 1 if any endpoint is unhealthy.
"""

import sys
import time
from datetime import datetime

import requests

SERVICES = [
    {"name": "JSONPlaceholder API", "url": "https://jsonplaceholder.typicode.com/todos/1"},
    {"name": "GitHub API", "url": "https://api.github.com"},
    {"name": "HTTPBin OK", "url": "https://httpbin.org/status/200"},
    {"name": "Simulated failed service", "url": "https://httpbin.org/status/503"},
]

TIMEOUT_SECONDS = 5
MAX_RETRIES = 2


def check_endpoint(name: str, url: str) -> dict:
    """Call one URL and record whether it answered, how fast, and any error."""
    result = {"name": name, "url": url, "status": "unknown", "ms": None, "code": None, "error": None}

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            start = time.time()
            response = requests.get(url, timeout=TIMEOUT_SECONDS)
            result["ms"] = int((time.time() - start) * 1000)
            result["code"] = response.status_code

            if 200 <= response.status_code < 300:
                result["status"] = "healthy"
            else:
                result["status"] = "unhealthy"
                result["error"] = f"HTTP {response.status_code}"
            break

        except requests.exceptions.Timeout:
            result["status"] = "timeout"
            result["error"] = f"No answer within {TIMEOUT_SECONDS}s (attempt {attempt}/{MAX_RETRIES})"

        except requests.exceptions.ConnectionError:
            result["status"] = "unreachable"
            result["error"] = "Could not connect"
            break

        except requests.exceptions.RequestException as e:
            result["status"] = "error"
            result["error"] = str(e)[:80]
            break

    return result


def print_report(results: list) -> int:
    """Print results. Return 1 if anything is not healthy."""
    print("=" * 65)
    print("PulseHealth External Service Health Check")
    print(f"Run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 65)

    problems = 0
    for r in results:
        label = "[ OK ]" if r["status"] == "healthy" else "[FAIL]"
        print(f"\n{label} {r['name']}")
        print(f"       Status: {r['status'].upper()}")
        if r["code"]:
            print(f"       HTTP:   {r['code']} in {r['ms']}ms")
        if r["error"]:
            print(f"       Error:  {r['error']}")
            problems += 1

    print("\n" + "=" * 65)
    print(f"Result: {len(results) - problems}/{len(results)} services healthy")
    return 1 if problems else 0


if __name__ == "__main__":
    results = [check_endpoint(s["name"], s["url"]) for s in SERVICES]
    sys.exit(print_report(results))
