# Module 14: Automation with Python (boto3)

**Ticket:** DEV-113, StackForge. On-call was doing AWS chores by hand: checking what's running, taking EBS snapshots before deploys, pulling CPU numbers, checking S3 settings.

**What I built:** `awstools`, a Python CLI that does those chores safely.
Tool repo: [vivianokose/stackforge-automation](https://github.com/vivianokose/stackforge-automation).
This folder holds the write-up, screenshots and runbook.

![architecture](architecture.png)

## The rules the tool follows

- Dry-run first. Anything that deletes needs `--apply`.
- It only deletes what it made (`AutomatedBy=awstools`).
- A second run on the same day changes nothing (idempotent).
- If it can't tell what something is, it logs and skips it.
- `s3-audit` and `uptime` exit 1 on a problem, so cron and CI can react.

## Steps

### 1. Local checks before touching AWS
moto fakes AWS in memory, so 24 tests run with no account and no keys.

![local checks](screenshots/m14-sentinel-001-local-checks.png)

### 2. Launch the test resources
One t3.micro whose root volume is tagged `Backup=true`, plus two buckets: one with versioning, one without. `scripts/teardown.sh` was written before `scripts/launch.sh`.

![launch](screenshots/m14-sentinel-003-launch.png)

### 3. Inventory
Every instance in the region, with missing `Environment`, `Project` and `Owner` tags flagged.

![inventory](screenshots/m14-sentinel-004-inventory.png)

### 4. Snapshot: dry-run, real run, second run
The dry-run lists the volume and creates nothing. The real run creates one snapshot. The second run skips it, because today's snapshot already exists.

![snapshot dry-run](screenshots/m14-sentinel-005-snapshot-dryrun.png)
![snapshot created](screenshots/m14-sentinel-006-snapshot-applied.png)
![snapshot in console](screenshots/m14-sentinel-007-snapshot-console.png)

### 5. Prune (dry-run)
Lists snapshots it would delete and deletes nothing.

![prune dry-run](screenshots/m14-sentinel-008-prune-dryrun.png)

### 6. S3 audit
The bucket without versioning is flagged and the command exits 1.

![s3 audit](screenshots/m14-sentinel-009-s3-audit.png)

### 7. Uptime with Slack alert
One healthy URL and one that returns 503. The 503 triggers a Slack message and an `Up=0` metric in CloudWatch.

![uptime](screenshots/m14-sentinel-010-uptime-check.png)
![slack alert](screenshots/m14-sentinel-011-slack-alert.png)
![cloudwatch metric](screenshots/m14-sentinel-013-cloudwatch-metric.png)

### 8. Scheduled with cron
`uptime` was scheduled every 5 minutes from WSL cron through `scripts/cron-run.sh`. The laptop slept overnight, so the log shows 7 runs with gaps, not a steady line.

![cron log](screenshots/m14-sentinel-012-scheduled.png)

### 9. CPU report
Average CPU from CloudWatch over the last hour. An idle t3.micro shows up as under-utilised.

![cpu](screenshots/m14-sentinel-014-cpu-report.png)

### 10. Stale instances
I stopped the instance, then listed instances stopped for 0+ days.

![stale](screenshots/m14-sentinel-015-stale-instances.png)

### 11. Teardown verified
The instance is terminated, and snapshots and buckets are deleted. The verify step shows 0 for each.

![teardown](screenshots/m14-sentinel-016-teardown-verified.png)

### 12. CI green
GitHub Actions runs ruff, mypy strict and pytest with a 70% coverage gate.

![ci](screenshots/m14-sentinel-002-ci-green.png)

## What the lab docs got wrong (and the fixes)

| Problem | Fix |
|---|---|
| No pagination on `describe_*` calls | Paginators everywhere |
| `datetime.utcnow()` (deprecated in 3.12) | `datetime.now(UTC)` |
| "Stopped too long" used launch time | Parse the real stop time from `StateTransitionReason` |
| CPU: one 1-hour period, takes `Datapoints[0]` | 5-minute periods, averaged |
| Slack post ignored failures | `raise_for_status()` |
| Snapshot re-runs made duplicates | Skip volumes with today's snapshot |
| Missing IAM actions (`DeleteSnapshot`, `DescribeSnapshots`, `CreateTags`, `PutMetricData`) | Listed in the runbook |

One more, found by the tests: moto writes the stop time as `UTC`, while real AWS writes `GMT`. The parser accepts both.

## boto3 client vs resource
A client is a thin layer over the AWS API that returns dicts, and it covers every service. A resource wraps those dicts in objects like `ec2.Instance(id)`. The boto3 team has said resources won't get new features, so this tool uses clients.

## What `--dry-run` means
Show exactly what would change, change nothing, exit cleanly. For deletes, the safe mode is the default and the dangerous mode needs a flag you have to type on purpose (`--apply`).

## CloudWatch in my words
AWS's metrics and logs service. EC2 sends CPU numbers there every 5 minutes for free. My tool reads those numbers, and also writes its own `Up` metric for each website it checks. To run `cpu` every hour: `0 * * * * $HOME/stackforge-automation/scripts/cron-run.sh cpu >> $HOME/awstools-cron.log 2>&1`.

## Runbook
[runbooks/awstools.md](runbooks/awstools.md)

## Cost
One t3.micro for about 14 hours (a planned 2 hour session ran overnight), one 8 GB snapshot for about 14 hours, two empty buckets, three custom metric series. Everything was torn down and verified at zero. Full entry in `INFRASTRUCTURE-LOG.md`.
