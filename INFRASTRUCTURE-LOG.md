# Infrastructure Log — nexaops-operations-lab

The per-module record of what was built, where, and what happened to it. This is the
detailed history that used to live in the Project instructions. It is kept here so the
live instructions stay short, and so any future session can read the full picture when a
specific module is in play.

Read this file when picking a module back up, resuming cloud work, or reproducing
something. The live instructions carry only the current cloud arrangement and a pointer
here.

Repo: nexaops-operations-lab (github.com/vivianokose/nexaops-operations-lab)
Active container registry: Docker Hub (vivianokose). The Module 6 Nexus registry is gone
(its AWS account was suspended).

---

## Current cloud arrangement (the one fact that matters most)

Borrowed-but-authorised AWS account. Not Vivian's own card, so cost discipline is
tighter than usual.
- IAM user: crixtal
- Account: 948102249482
- Region: us-east-1
- Free-tier-restricted: t3.small and t3.micro are allowed; t3.medium is BLOCKED.
- Standing budget alarms left in place: clearops-eks-monthly ($15),
  stackforge-monthly-budget ($5).
- Pattern: spin up at the start of a session, tear down at the end. Nothing is left
  running overnight.

History of earlier arrangements (for context only): the original AWS account was
suspended during Module 8; Module 8 was rebuilt on Linode (since destroyed); Module 9
onward uses the borrowed account above.

---

## Teardown gotchas (hard-won, don't relearn these)

- Delete in REVERSE dependency order. A VPC will not delete while anything still lives
  in it.
- The NAT gateway and its network interface (ENI) must be deleted individually BEFORE
  the VPC will delete. This is what broke the Module 9 teardown on first run.
- A NAT gateway (~$32/month) and a forgotten load balancer (~$16/month) bill around the
  clock whether or not anything uses them. Unattached Elastic IPs bill too.
- `aws s3 rb --force` does NOT empty a versioned bucket. It clears current objects but
  leaves every old version and delete marker, and the bucket refuses to delete while any
  version remains. List and delete the versions and delete markers first, then `rb`.
  (Hit this on the Module 12 Terraform state bucket.)
- For EKS: delete the Ingress FIRST so the controller removes the ALB, confirm the ALB is
  gone, THEN delete the cluster. Otherwise the ALB and its security groups orphan.
- Terraform cannot manage its own state backend, so the S3 state bucket and DynamoDB lock
  table are created and deleted by hand, outside the Terraform run.

---

## Module 5 (Cloud/IaaS, folder 05-cloud-iaas)

Built viviancloud-vpc. The web server (viviancloud-web) has since been TERMINATED and its
Elastic IP released. Nothing from this module is still running.

---

## Module 6 (Nexus, folder 06-nexus) — infra GONE

Dedicated m7i-flex.large EC2 (8GB) with Elastic IP 32.196.216.219, in viviancloud-vpc,
security group nexaops-nexus-sg (ports 22/8081/8082 to my IP). Nexus 3.94 ran as limited
OS user 'nexus' via systemd. Repos: the pre-built Maven set plus npm-hosted, pypi-hosted,
docker-hosted. Published: user-service JAR (Maven) and notification-service (npm) from
Module 4; report-service wheel (PyPI) and report-service Docker image, both built new in
this module. Least-privilege login user: nexaops-deploy. Inventory script at
06-nexus/scripts/nexus-inventory.sh.

Status: the AWS account was suspended, so the Nexus EC2 is gone and unreachable. All
registry work since then uses Docker Hub instead (see Module 8).

---

## Module 7 (Docker/Containers, folder 07-docker) — COMPLETE & PUBLISHED

SwiftMove Node + MySQL app. Multi-stage build 1.11GB -> 133MB; non-root UID 10001;
cosign-signed; pushed to Docker Hub and (at the time) Nexus. Full docs + 18 screenshots,
all published across the standing set.

---

## Module 8 (CI/CD with Jenkins, folder 08-jenkins) — COMPLETE & PUBLISHED, infra DESTROYED

Full Jenkins pipeline on TWO Linode servers (voyageai-jenkins 4GB + voyageai-app 2GB,
Newark). Pipeline: checkout, compute-version (semver from feat:/fix: commit prefix), lint,
test, build & push (via shared library) to Docker Hub, deploy (main only, docker pull+run
over ssh), verify (/health), tag release. Plus: GitHub webhook auto-trigger (firewall
opened only to GitHub's webhook IP ranges), multibranch pipeline with PR status checks, a
shared library (jenkins-shared-lib repo, registered in Jenkins as 'voyageai-lib', function
buildAndPushImage), and a security fix for insecure secret interpolation.

Two SEPARATE repos created this module (both public, correct exceptions to the
everything-in-portfolio rule):
- github.com/vivianokose/voyageai-booking-api (the Node app + its Jenkinsfile)
- github.com/vivianokose/jenkins-shared-lib (the reusable pipeline library)

Docker Hub is the active registry (vivianokose), tags are semver (0.1.0, 0.1.1...).
Jenkins credentials used (IDs): jenkins-deploy-key (SSH), app-server-ip (secret text),
dockerhub-credentials (user+token), github-token (user+PAT, repo + admin:repo_hook).

ALL LINODE INFRA DESTROYED at module end (both servers + voyageai-fw firewall gone). The
pipeline is reproducible from the Jenkinsfile + the disaster-recovery runbook at
08-jenkins/runbooks/jenkins-disaster-recovery.md.

Notes worth keeping: Jenkins needs Java 21 on its own server (Java 17 fails to start with
"minimum required version Java 21").

---

## Module 9 (Cloud Fundamentals on AWS, folder 09-cloud-fundamentals) — COMPLETE, DESTROYED

Built the StackForge architecture on the borrowed AWS account: stackforge-vpc
(10.0.0.0/16) with four subnets across us-east-1a and us-east-1b, internet gateway, one
NAT gateway, S3 gateway endpoint. Three chained security groups (ALB accepts public
HTTP/HTTPS; app servers accept 3000 only from the ALB's SG; database accepts 3306 only
from the app SG, referencing groups rather than IPs). Two EC2 app servers launched with NO
key pair and reached via SSM Session Manager. An ALB across both AZs with /health checks.
RDS MySQL in private subnets, public access off, connected from an app server using the
MariaDB client with --ssl-verify-server-cert (NOT MySQL's --ssl-mode=VERIFY_IDENTITY,
which that client rejects). S3 bucket with versioning on and all public access blocked.
IAM role narrowed from AmazonS3FullAccess to a two-statement policy naming one bucket,
verified by `aws s3 ls` returning AccessDenied. Budget alarm set first, at $5.

The optional Jenkins-deploys-via-SSM-SendCommand lab was DELIBERATELY SKIPPED and
documented as a scope decision (Module 8 already proved automated deployment; rebuilding
Jenkins would have cost hours and money for a variation). The pattern is written up in
09-cloud-fundamentals/retro.md.

ALL AWS RESOURCES DESTROYED at module end. Only the budget alarm was deliberately left.

---

## Module 10 (Container Orchestration with Kubernetes, folder 10-kubernetes) — COMPLETE & PUBLISHED

Ran fully on the two-stage method (subject primer before videos, then all concepts as
concrete problems before any kubectl) and it worked well on a dense subject. Built the
ClearOps three-tier app (frontend, API, Redis) on a LOCAL Minikube cluster in WSL, no
cloud cost. Deployments + Services (frontend NodePort 30080, API and Redis ClusterIP
internal-only), ConfigMap, HPA (2->6 on 60% CPU, proven under load), self-healing (proven
by deleting pods), rolling updates + rollback, Redis as a StatefulSet with a
PersistentVolumeClaim (proven to survive pod deletion where a plain Deployment lost data),
a NetworkPolicy (Redis accepts only app:clearops-api, enforced by kindnet and verified
both directions), packaged the app with BOTH Helm and Kustomize, and a deliberate-break
debug drill. Everything lives in the portfolio repo under 10-kubernetes/ (kept there, NOT
a separate clearops-kubernetes repo, since it's demo material not a reusable artifact).
Cluster deleted at module end.

Kubernetes learnings worth not relearning:
- Build images into Minikube's own docker daemon (eval $(minikube docker-env) then
  DOCKER_BUILDKIT=0 docker build, or minikube image build) with imagePullPolicy: Never.
- A stale months-old Minikube cluster with dozens of pods needed minikube delete first.
- check-yaml pre-commit hook chokes on Helm templates and multi-doc YAML, so it now has
  args:[--allow-multiple-documents] and excludes the chart templates folder.
- rollout undo is a toggle (go back one step, not to the original) and history is finite,
  so the manifest in git is the real source of truth.
- describe|tail hides the Events; use grep -A 15 "Events:".

---

## Module 11 (Managed Kubernetes / EKS, folder 11-eks) — COMPLETE & PUBLISHED, DESTROYED

ClearOps on Amazon EKS. Key lessons worth not relearning:
- Free-tier-restricted account: t3.medium is BLOCKED; t3.small works. The lab's default
  node type had to be changed.
- The lab's k8s version (1.30) was retired; used 1.32 instead. Check available versions
  before running.
- The community EKS module does not grant the creating IAM user cluster access by default
  under the newer EKS access-entry system. Add yourself with create-access-entry +
  AmazonEKSClusterAdminPolicy for the crixtal user.
- Teardown order: delete the Ingress first so the controller removes the ALB, confirm the
  ALB is gone, THEN delete the cluster.

All torn down the same session.

---

## Module 12 (Infrastructure as Code / Terraform, folder 12-terraform) — COMPLETE & PUBLISHED, DESTROYED

Rebuilt the StackForge architecture as Terraform, plus an EKS stack, all on the borrowed
AWS account.
- Remote state backend: S3 bucket stackforge-terraform-state-948102249482 (versioned,
  encrypted, public-blocked) + DynamoDB table stackforge-terraform-locks. Created and
  (at module end) deleted BY HAND, since Terraform cannot manage its own backend.
- StackForge stack (18 resources): VPC 10.0.0.0/16, 4 subnets, IGW, route table, 2 chained
  security groups, 2x t3.micro EC2, RDS MySQL db.t3.micro, S3 bucket. Four own modules
  (networking, compute, database, storage) wired output -> variable.
- EKS stack (52 resources): community VPC + EKS modules, k8s 1.32, 2x t3.small,
  enable_irsa=true, single NAT. Plus a custom app-iam module that builds an IRSA role for
  any pod (cluster + namespace + service account -> role ARN).
- Import and drift both demonstrated.
- CI: .github/workflows/terraform-ci.yml runs fmt, validate, tflint, tfsec (soft_fail),
  checkov (soft_fail) on any PR that touches a .tf file.
- Resilience test passed: destroy -> apply -> identical (73 resources total across both
  stacks), then destroy. Verified clean.

Terraform lessons worth not relearning:
- count breaks when you scale past the number of subnets (index error).
- for_each over not-yet-created resource ARNs fails at plan time; use count instead (only
  the length needs to be known up front).
- DynamoDB lock param is deprecated (use use_lockfile) — harmless warning.
- The EKS community module's inline_policy is deprecated — harmless warning from the
  module's own code.
- State holds secrets in plain text; sensitive=true only hides from output, not from
  state. Protect with an encrypted, access-controlled backend.
- The community EKS module doesn't auto-grant IAM user cluster access under the
  access-entry system (same as Module 11).
- `aws s3 rb --force` does not empty a versioned bucket (see teardown gotchas above).

ALL AWS RESOURCES DESTROYED, state backend deleted by hand, account verified clean.

---

## Separate repos (exceptions to the everything-in-portfolio rule)

- github.com/vivianokose/voyageai-booking-api (Module 8 Node app + its Jenkinsfile)
- github.com/vivianokose/jenkins-shared-lib (Module 8 reusable pipeline library)

Everything else lives inside nexaops-operations-lab under its module folder.

## Module 12.5: GitOps with ArgoCD (folder 12.5-gitops-argocd)

**Status:** COMPLETE, documented, torn down (6 November 2026). Content not yet published.

**Where it ran:** local Minikube in WSL (Docker driver, 4GB, 2 CPUs, Kubernetes v1.37.0, metrics-server). No cloud, no cost. WSL raised to 10GB RAM + 4GB swap via `C:\Users\chiam\.wslconfig` (left in place).

**Built**
- ArgoCD v3.5.6 (server and CLI pinned; CLI checksum-verified). Admin password rotated, initial Secret deleted. Local `viewer` account with role:readonly, empty policy.default.
- Config repo **github.com/vivianokose/clearops-gitops** (public): Kustomize base + dev/staging overlays for ClearOps; sync waves; PostSync smoke-test hook; AppProjects `clearops` and `platform`; App of Apps `root` (prune off); ApplicationSet (git directory generator, preserveResourcesOnDeletion); notifications posting GitHub commit statuses.
- App repo **github.com/vivianokose/clearops-app** (public): services + Jenkinsfile. API version baked in at build time; unknown paths now return 404.
- Jenkins 2.580.2 in Docker on the laptop (127.0.0.1:8090, Docker socket mounted, documented risk). Pipeline: pinned GitHub host key, version from rendered dev overlay, skip published tags, hadolint, build, /health version test, push, `kustomize edit set image` + commit to clearops-gitops via a one-repo deploy key. No deploy stage, no cluster credentials.
- Sealed Secrets v0.41.2 (controller via kubectl). Redis requires a password from a per-namespace SealedSecret.
- Images on Docker Hub **crystalvivian**: clearops-api and clearops-frontend 1.0.x to 1.2.0.

**Proven**
- Drift reverted by self-heal in about 2 seconds; prune removed a retired ConfigMap; Redis PVC not ArgoCD-managed so prune-safe.
- Real bad release 1.1.1 (`d3478e1`, 0 records) rolled back with `git revert` (`b2f5e65`); fix shipped as 1.1.2 (`505a6ac`) after the tag guard skipped 1.1.1.
- Promotion dev to staging by PR #1. App of Apps children handed to an ApplicationSet with zero pod restarts.
- Commit statuses on GitHub for deployed commits.

**Incidents worth remembering**
- First sync failed: HPA Degraded (no metrics on a new pod) blocked later waves. Fixed with syncPolicy.retry.
- Jenkins build produced tag `..1` (version parser broken by a `newName` line). Fixed by reading the rendered overlay and validating.
- Emptying `argocd/apps` in one commit gave "app path does not exist"; ArgoCD refused to act. Add and remove in one commit.
- A GitHub token was printed on screen (pasted in place of the prompt). Revoked, history scrubbed, replaced.
- Wildcard copy pushed 50 stray screenshots to the public repo (no live secret). Removed in PR #40. Copy by name pattern; secret scanners can't read images.

**Teardown (6 November 2026)**
- `docker compose down -v` (Jenkins and its credential volume deleted), `minikube delete --all`.
- Deploy key removed from clearops-gitops; Docker Hub token, GitHub commit-status token and the exposed token deleted.
- Docker images, build caches and 21 unused volumes pruned (about 5GB inside WSL). Kept volumes: swiftmove_mysql_data, vault-stack_pg_data, vault-stack_redis_data, vscode.
- Sealed files in clearops-gitops cannot be decrypted any more (key died with the cluster). Reseal on rebuild.

**Docs:** 12.5-gitops-argocd/README.md, architecture.png/.svg, runbooks/gitops-rollback.md, jenkins/, final-state.txt, 26 screenshots (PRs #39, #40, plus the diagram PR).

## Module 13: Python for DevOps

**Date:** 30 November 2026
**Provider:** AWS, account 948102249482 (IAM user crixtal), us-east-1
**Repos:** nexaops-operations-lab/13-python (scripts + docs), github.com/vivianokose/tagaudit (tool + CI)

| Resource | Details | Lifetime | Status |
|---|---|---|---|
| EC2 instance i-077c4ba62abba8be0 | t3.micro, Amazon Linux 2023 (SSM-resolved AMI), default VPC, no key pair, tagged Name/Project/Env/Module and deliberately missing Owner | about 5 minutes | Terminated, confirmed with `aws ec2 wait instance-terminated` |

- Pre-flight: caller identity confirmed, both budget alarms present (clearops-eks-monthly, stackforge-monthly-budget), default VPC present.
- Purpose: a real target for `tagaudit ec2`. It flagged the missing Owner tag (exit 1), passed after the tag was added (exit 0), and showed no instances after termination.
- Nothing left running. No volumes, IPs or security groups created beyond the instance's own root volume, which was deleted on termination.
- Local only: Phase 1 scripts use a venv at 13-python/.venv (gitignored). tagaudit uses uv's .venv (gitignored).

## Module 14: Automation with Python (boto3)

**Date:** 11 to 12 December 2026
**Provider:** AWS, account 948102249482 (IAM user crixtal), us-east-1
**Repos:** nexaops-operations-lab/14-automation (docs), github.com/vivianokose/stackforge-automation (awstools CLI + CI)

| Resource | Details | Lifetime | Status |
|---|---|---|---|
| EC2 instance i-08ffbcc6367207bfb | t3.micro `m14-sentinel`, Amazon Linux 2023 (SSM-resolved AMI), default VPC, no key pair, IMDSv2 required, root volume tagged Backup=true | about 14 hours (11 Dec 23:00 to 12 Dec 13:05 WAT) | Terminated by teardown.sh |
| EBS snapshot snap-024cf8883932207f3 | 8 GiB volume, 1.61 GiB stored, tagged AutomatedBy=awstools | about 14 hours | Deleted by `awstools prune --apply` |
| S3 buckets m14-vivian-good-20261211, m14-vivian-bad-20261211 | Empty; good had versioning on, bad had it off on purpose | about 14 hours | Deleted by teardown.sh |
| CloudWatch custom metric awstools/uptime (Up) | 3 URL series | n/a | Left behind on purpose |

- Pre-flight: caller identity confirmed, both budget alarms present (clearops-eks-monthly, stackforge-monthly-budget), default VPC present.
- Planned for about 2 hours. A nap turned the session into an overnight run, so it ran about 14 hours. Cost is still cents for a t3.micro, one small snapshot and two empty buckets.
- awstools proved itself live: inventory flagged a removed Environment tag, snapshot ran once then skipped, prune dry-run listed only its own snapshot, s3-audit exited 1 on the unversioned bucket, uptime alerted Slack, cpu flagged the idle instance (0.55%), stale found the stopped instance.
- Real finding: https://viviancloud.site returned 404 during the uptime check. To investigate separately.
- Cron (every 5 minutes, WSL) logged 7 runs in about 12 hours. The laptop slept, so the log has gaps. Cron line removed.
- Teardown verified with direct AWS queries: 0 instances, 0 volumes, 0 snapshots, 0 buckets. The script's own verify lines printed garbled (labels overwritten); the script source was checked and is fine. Cause not yet confirmed.
- Left behind on purpose: custom metric data (cannot be deleted, no new data means no charge, expires after 15 months).
- Local only: `awstools` installed with `uv tool install`; webhook secret in ~/.config/awstools/env (chmod 600, not in git).

**Docs:** 14-automation/README.md, architecture.png/.svg, runbooks/awstools.md, 17 screenshots (m14-sentinel-001 to 016, plus 007-II).
