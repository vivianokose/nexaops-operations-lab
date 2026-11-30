# Module 13: Python for DevOps

Five small Python tools that take over manual checks for **PulseHealth**, a health-tech company with a mixed fleet of API, database and dev servers. Each one replaces a job someone was doing by eye.

The second half of this module turns these skills into a real, installable tool: **[tagaudit](https://github.com/vivianokose/tagaudit)**, which audits AWS EC2 instances for missing tags.

![Module 13 architecture](architecture.png)

---

## The scripts

| Script | The manual job it replaces | Key skills |
|---|---|---|
| `01_server_classifier.py` | Checking which production servers meet the minimum spec | lists, dictionaries, loops, `if`/`else`, functions |
| `02_log_parser.py` | Reading logs by eye to find errors | reading and writing files, `with`, list comprehensions |
| `03_inventory_reporter.py` | Noticing when a service is running fewer copies than it should | JSON, exit codes |
| `04_health_checker.py` | Checking outside services are up | `requests`, HTTP status codes, timeouts, `try`/`except` |
| `05_inventory_csv.py` | Adding up server resources from a spreadsheet | CSV, type conversion, grouping totals |

## Run them

```bash
cd 13-python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python3 scripts/01_server_classifier.py
python3 scripts/02_log_parser.py
python3 scripts/03_inventory_reporter.py; echo "exit: $?"
python3 scripts/04_health_checker.py;    echo "exit: $?"
python3 scripts/05_inventory_csv.py
```

---

## 1. Server classifier

Flags production servers below 8GB RAM or 4 CPU cores. Non-production servers are reported separately.

![Server compliance report](screenshots/m13-01-classifier.png)

**Data types used:** each server is a **dictionary** (details by label), the fleet is a **list** of them, names and environments are **strings**, CPU and RAM are **integers**, and every check produces a **True/False** answer.

## 2. Log parser

Reads the application log, keeps only ERROR lines, and writes them to `error_report.txt`.

![Log parser output](screenshots/m13-02-log-parser.png)

**Why `with open(...)`:** the `with` block closes the file automatically when it ends, even if the script crashes halfway through. Without it, a crash can leave files open or half-written, and a long-running tool can run out of file handles.

## 3. Service inventory reporter

Reads a JSON list of services and compares running copies to expected copies.

![Inventory report with exit code 1](screenshots/m13-03-inventory.png)

**Why it exits with code 1:** an exit code is how a script tells whatever ran it whether things went well. `0` means success, and anything else means failure. CI tools like Jenkins and GitHub Actions stop the pipeline on a non-zero code, so this script can block a deploy while a service is degraded.

## 4. External health checker

Calls each endpoint with a 5 second timeout and one retry on timeout.

![Health check results](screenshots/m13-04-health-check.png)

**Why separate `except` blocks:** a timeout is worth retrying, but a connection failure or bad URL isn't. Catching each one separately lets the script react correctly and say exactly what went wrong. One broad `except Exception` would hide real bugs behind a vague message.

## 5. CSV inventory

Reads the server spreadsheet and totals CPU, RAM and disk per environment.

![CSV inventory totals](screenshots/m13-05-csv-inventory.png)

**The trap it avoids:** everything read from a CSV arrives as text, and text compares letter by letter, so `"32" > "8"` is **False**. The script converts number columns with `int()` as soon as each row is read.

---

## Phase 2: tagaudit, a real tool against real AWS

Untagged cloud resources are how bills grow quietly. Nobody knows who owns a server, so nobody dares delete it. **[tagaudit](https://github.com/vivianokose/tagaudit)** lists every live EC2 instance missing a required tag (`Project`, `Owner`, `Env` by default) and exits with code 1, so it can fail a pipeline.

It lives in its own repo because it's a standalone, installable tool with its own CI. Built with `uv`, `typer`, `rich` and `boto3`, checked by `ruff` and `mypy --strict`, and tested with `pytest` against mocked AWS responses.

**Quality checks pass locally:** lint, strict types, 5 tests, 94% coverage.

![Ruff, mypy and pytest all passing](screenshots/m13-06-tagaudit-checks.png)

**Breaking the rule on purpose.** I launched a t3.micro with every tag except `Owner`. tagaudit caught it and exited 1.

![tagaudit flags the missing Owner tag](screenshots/m13-07-tagaudit-caught.png)

**Fixing it.** After adding the tag, the audit went green and exited 0. The instance was then terminated and confirmed gone in the same session.

![tagaudit passes after the tag is added](screenshots/m13-08-tagaudit-fixed.png)

**CI on every push.** GitHub Actions runs the same lint, type and test checks.

![GitHub Actions run passing](screenshots/m13-09-ci-green.png)

**Bugs fixed from the original lab:** a mutable default argument, a "no violations" message that only appeared when there were no instances at all, missing `boto3` and type-stub dependencies, and terminated instances being reported as if they were still live.

---

## What I'd carry into real work

- Convert data to the right type the moment it enters your script.
- Use exit codes so pipelines can act on results.
- Handle each kind of failure on purpose, rather than catching everything.
- Keep every project's packages in its own venv, and record them in `requirements.txt`.
