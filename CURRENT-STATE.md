# Current State

**Repo:** https://github.com/vivianokose/nexaops-operations-lab
**Updated:** 12 December 2026

## Where I am

- **Module 14, Automation with Python (boto3): COMPLETE.** Labs, teardown and docs done. Content set (Hashnode, dev.to, Medium, Substack, LinkedIn) is drafted but must be rewritten with the real outputs before publishing.
- **Module 13, Python for DevOps: COMPLETE.** Content drafted, publishing not confirmed.
- **Module 12.5, GitOps with ArgoCD: COMPLETE.** Content drafted, publishing not confirmed.
- **Next:** publish content (Hashnode first, Module 13 before Module 14), then the next module. I will name it.

## What is running

Nothing. No AWS resources (verified at 0 instances, volumes, snapshots and buckets), no cron line, no cluster, no Jenkins.

## Live repos

- Module 14 tool: https://github.com/vivianokose/stackforge-automation (awstools CLI, CI green, main protected)
- Module 13 tool: https://github.com/vivianokose/tagaudit
- Module 12.5 config repo: https://github.com/vivianokose/clearops-gitops
- Module 12.5 app repo: https://github.com/vivianokose/clearops-app
- Docker Hub: crystalvivian

## Open items

- Rewrite the Module 14 content set with real outputs (the laptop slept, so cron runs had gaps; viviancloud.site returned 404), then publish.
- Investigate why https://viviancloud.site returns 404.
- Fix the garbled verify lines printed by stackforge-automation/scripts/teardown.sh (labels overwritten; cause not confirmed). Do it by branch and PR.
- Pin stackforge-automation on the GitHub profile; add awstools to viviancloud.site and the resume.
- Update the project instructions: module list (12.5, 13 and 14 done).
