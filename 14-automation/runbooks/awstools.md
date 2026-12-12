# Runbook: awstools

Tool repo: https://github.com/vivianokose/stackforge-automation

## Commands and flags

| Command | Key flags | Safe to run any time? |
|---|---|---|
| `awstools inventory` | `--region`, `--owner` | yes, read only |
| `awstools snapshot` | `--region`, `--dry-run` | yes, makes at most one snapshot per tagged volume per day |
| `awstools prune` | `--older-than-days N`, `--apply` | yes without `--apply` (dry-run) |
| `awstools s3-audit` | `--prefix` | yes, read only, exits 1 on violation |
| `awstools cpu` | `--hours`, `--owner` | yes, read only |
| `awstools uptime URL...` | `--no-metrics`, `SLACK_WEBHOOK_URL` env | yes, writes 1 metric per URL, exits 1 on failure |
| `awstools stale` | `--days`, `--owner`, `--apply`, `--yes` | yes without `--apply` |

Add `-v` before the command for debug logs: `awstools -v snapshot --dry-run`.

## Before any destructive run

1. Run it without `--apply` first and read every line of the dry-run.
2. Check the region: `echo $AWS_DEFAULT_REGION`.
3. Check the account: `aws sts get-caller-identity --query Account`.
4. Only then add `--apply`.

## Recovering from a bad run

**`prune --apply` deleted a snapshot you needed**
- EBS snapshots can't be undeleted unless the Recycle Bin had a retention rule for snapshots before the delete.
- Check: `aws rbin list-rules --resource-type EBS_SNAPSHOT`. If a rule exists, restore with
  `aws ec2 restore-snapshot-from-recycle-bin --snapshot-id snap-...`.
- If there is no rule, the snapshot is gone. Re-run `awstools snapshot` to take a fresh one, and add a Recycle Bin rule so it can't happen again.

**`stale --apply` terminated the wrong instance**
- Termination is permanent. The root volume is usually deleted with it (DeleteOnTermination).
- Restore from the latest `awstools` snapshot: create a volume from it in the same AZ, then launch a replacement and attach it, or register an AMI from the snapshot.
- Prevention: tag important instances, use `--owner`, and turn on termination protection for anything that matters.

**`snapshot` made too many snapshots**
- It skips volumes that already have today's snapshot, so a re-run won't pile them up.
- To clean up: `awstools prune --older-than-days 0` (read the list), then add `--apply`.

**`uptime` keeps alerting but the site is fine**
- Run it by hand: `awstools -v uptime https://viviancloud.site --no-metrics`.
- Status `0` means no response (DNS, timeout, TLS). Any other code is the real HTTP status.
- If Slack itself fails, the command errors loudly on purpose (`raise_for_status`).

**cron stopped running**
- WSL cron only runs while WSL is open: `sudo service cron status`, then `sudo service cron start`.
- Check `~/awstools-cron.log` for the last `===` line and any error below it.
- cron has a tiny PATH. `scripts/cron-run.sh` sets it; make sure `which awstools` works after `uv tool install .`.

**AccessDenied**
- The IAM user needs: `ec2:DescribeInstances`, `ec2:DescribeVolumes`, `ec2:DescribeSnapshots`,
  `ec2:CreateSnapshot`, `ec2:CreateTags`, `ec2:DeleteSnapshot`, `ec2:StopInstances`, `ec2:TerminateInstances`,
  `s3:ListAllMyBuckets`, `s3:GetBucketPublicAccessBlock`, `s3:GetBucketVersioning`,
  `cloudwatch:GetMetricStatistics`, `cloudwatch:PutMetricData`.

## Leaked Slack webhook

1. In Slack: the app's Incoming Webhooks page, remove the webhook.
2. Create a new one and put it only in `~/.config/awstools/env` (`chmod 600`).
3. Check git history: `gitleaks detect`. If it was committed, treat it as public, even after deleting the file.
