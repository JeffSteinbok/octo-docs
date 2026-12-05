---
layout: default
title: Engineering Harness
nav_order: 5
has_children: true
---

# Engineering Harness

Octo turns recurring failures and operational drift into reviewed fixes. Scheduled checks collect evidence, findings become GitHub issues when they need action, and the owner approves which issues to work on. Octo·Orca coordinates implementation, independent review, and health-checked deployment. Discord carries progress and owner decisions, and the GitHub App records the bot’s work. Incidents also feed back into the checks, so the next rollout can catch the same failure earlier.

```mermaid
flowchart LR
    A["Scheduled checks and incidents"] --> B["Findings and evidence"]
    B --> C["GitHub issue"]
    C --> D["Octo·Orca #coding thread and decision card"]
    D --> G["Verified owner decision"]
    G --> E["Implementation and independent review"]
    E --> H["GitHub App records bot changes"]
    E --> F["Health-checked deployment"]
    F --> A
```

## Weekly agent review

Every Sunday evening, the [agent-review skill](https://github.com/JeffSteinbok/openclaw-hub/tree/main/skills/agent-review) scans the past week's session trajectories and memory for recurring tool failures, scheduled job errors, user corrections, and capability gaps. It files significant findings as issues and skips those that already have a matching open issue. An hour later, the `agent-review-labels` job uses a [decision model](decision-models) to suggest a category and flag possible duplicates. The gate is log-only while its decisions are evaluated.

[Octo·Orca](harness/robots) sweeps the backlog for owner-approved issues. Larger changes get an approved written plan. Implementation happens in a separate worktree, an independent reviewer checks the commit, and required checks run before publishing. Changes to running services have their own approval and health checks.

## Discord approvals and GitHub identity

Octo·Orca posts engineering tasks in Discord’s `#coding` channel, with one thread per issue. Approval cards give the owner buttons for the actual choices, including when away from the LAN or the Orca app. The [Orca Discord Bridge](https://github.com/JeffSteinbok/orca-discord-bridge) uses a separate Discord app from OpenClaw. A button tap counts only when Orca verifies the bridge’s signed, non-audit receipt for the exact item and its current pending question. Hold leaves the work paused. Typed “approved” text does not grant approval. See [Robots](harness/robots).

Octo·Orca uses short-lived GitHub App installation tokens. Its commits, comments, and labels are attributable to `octo-orca[bot]`. The owner approval label still counts only when the GitHub timeline shows that the owner applied it.

## Incidents and postmortems

Octo writes up significant incidents in GitHub issues labeled `incident`. A Gateway recovery incident, for example, recorded the outage, timeline, upstream bug, and follow-up checks. The [Health Check](healthcheck#why-it-exists) now catches the same combination of readiness, log, and scheduler signals.

For a failed rollout, keep the before and after reports, record which checks returned NO-GO, and capture the result of verifying again after rollback. Turn the missing signal into a probe or test and track the fix through the same issue workflow. The retired Linux [Config Watchdog](https://github.com/JeffSteinbok/openclaw-hub/tree/main/services/config-watchdog) could also file an incident when automated recovery was exhausted. On macOS, scheduled readiness alerts and named health checks provide the evidence for investigation.

## Adopting ideas from Lobster

On Monday morning, Octo scans [Lobster's changelog](https://lobster.shahine.com/changelog/), a separate OpenClaw deployment's account of what changed. The `lobster-changelog-gate` runs first. It compares entries against the prior snapshot and scores each new entry for whether Octo should adopt or investigate it, or skip it as specific to Lobster's setup. The gate records its decisions in log-only mode.

The weekly agent scan compares the same changelog with the prior snapshot, summarizes new entries and adoption ideas in Discord, then saves the snapshot for the next week. A maintainer can turn a candidate into an issue with a concrete adaptation and acceptance checks. The scan itself publishes a summary, and issue selection follows the normal approval workflow.

## Docs validation

A weekly check compares the documentation manifest with the OpenClaw config, cron inventory, and service sources. The rendered site can also be checked for broken local links and incomplete tables. The scheduled job reports findings in its output. The publishing pipeline checks the generated site for sensitive data. See [About These Docs](about-docs).

## Health checks

Hold the live-change lock to serialize rollouts. Declare the expected changes for one named step, run `healthcheck.py baseline`, apply the change, then run `verify` or `wait-ready` after a restart. A NO-GO identifies regressions or undeclared differences. Keep the lock through verification or rollback. See [Health Check](healthcheck).

## Security audit and connection watch

A daily Orca automation compares OpenClaw's deep security audit against an accepted baseline. New, removed, or changed findings and relevant version changes prompt review. See the [Security Model](security-model#security-audit-findings-we-accept).

The [Connection Watcher](connection-watch) looks for unfamiliar Gateway connections, MCP clients, and pairing activity. It groups related events and uses live-change timing to give alerts deployment context.

## Backups

[Config Backup](plugins/config-backup) exports configuration and scheduled jobs and commits sanitized configuration and agent workspaces to private Git storage. A separate weekly backup captures recoverable OpenClaw state and keeps an encrypted offsite copy. Keep the restore credentials separate and use the wider backup when you need to restore local state that Git omits.
