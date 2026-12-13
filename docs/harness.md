---
layout: default
title: Engineering Harness
nav_order: 5
has_children: true
---

# Engineering Harness

Octo turns recurring failures and operational drift into reviewed fixes. Scheduled checks collect evidence, findings become GitHub issues when they need action, and the owner approves which issues to work on. Octo-Orca coordinates implementation, independent review, and health-checked deployment. The [Discord bridge](https://github.com/JeffSteinbok/orca-discord-bridge) carries progress, and the owner can answer in Orca or, for low-risk questions, on a Discord approval card. Incidents also feed back into the checks, so the next rollout can catch the same failure earlier.

<style>
.harness-diagram .mermaid > svg {
  width: 100%;
  height: auto;
}
.harness-diagram-hint {
  display: none;
}
@media (max-width: 50rem) {
  .harness-diagram-hint {
    display: block;
  }
}
</style>

<p class="harness-diagram-hint">Scroll the diagram horizontally for all four participants.</p>

<div class="harness-diagram" markdown="1">

```mermaid
---
config:
  sequence:
    useMaxWidth: false
    width: 115
    actorMargin: 30
    messageFontSize: 16
    wrap: true
    mirrorActors: false
---
sequenceDiagram
    accTitle: From GitHub issue to reviewed change
    accDescr: The owner answers in Orca or on a low-risk Discord card. Orca verifies Discord replies and coordinates a fix before workers publish as the Octo Orca GitHub App.
    participant G as GitHub
    participant O as Octo-Orca
    participant B as Discord bridge
    actor U as Owner
    G-->>O: Owner-approved issue
    O->>O: Open item question
    alt Orca Desktop or Mobile
        U->>O: Answer on item
    else Low-risk Discord card
        O->>B: Send pending ask
        B->>U: Post card
        U->>B: Click in Discord
        B-->>O: Mail signed receipt
        O->>B: Verify signed receipt
        B-->>O: Verified choice
    end
    O->>O: Record owner decision
    opt Owner approves
        O->>O: Run fix, review and checks
        O->>G: Publish as octo-orca[bot]
    end
```

</div>

Octo-Orca runs in the Orca app and dispatches local Codex and Claude workers. To hand a request to OpenClaw, Orca invokes the local OpenClaw CLI targeting the relay agent with a `Handoff:` first line. OpenClaw sends requests back through its `orca_send` plugin, which delivers Orca mail. See [Robots](harness/robots) for the handoff details and [ChatGPT Connector](mcp-chatgpt#chatgpt-into-openclaw) for the Mac’s MCP and webhook services.

## Shared tools on the Mac

Use the shared Node 24 LTS install for repo checks. ShellCheck and actionlint live in the same account's local bin directory.

```sh
export PATH="$HOME/.local/toolchains/node-24/bin:$HOME/.local/bin:$PATH"
node --version
shellcheck --version
actionlint --version
```

Claude Code reads `~/.claude/CLAUDE.md` and Codex reads `~/.codex/AGENTS.md`. Existing Orca-managed Codex account homes also carry the instructions because they set their own `CODEX_HOME`. Use these installs for checks, keep pip's user cache enabled across project virtual environments, and delete your own large scratch files when done. Keep toolchain and installer downloads out of session scratch.

## Weekly agent review

Every Sunday evening, the [agent-review skill](https://github.com/JeffSteinbok/openclaw-hub/tree/main/skills/agent-review) scans the past week's session trajectories and memory for recurring tool failures, scheduled job errors, user corrections, and capability gaps. It files significant findings as issues and skips those that already have a matching open issue. An hour later, the `agent-review-labels` job uses a [decision model](decision-models) to suggest a category and flag possible duplicates. The gate is log-only while its decisions are evaluated.

[Octo-Orca](harness/robots) sweeps the backlog for owner-approved issues. Larger changes get an approved written plan. Implementation happens in a separate worktree, an independent reviewer checks the commit, and required checks run before publishing. Changes to running services get health checks. High-risk changes also need separate approval in Orca.

## Discord approvals and GitHub identity

Octo-Orca posts milestones through the [Discord bridge](https://github.com/JeffSteinbok/orca-discord-bridge) in Discord’s `#coding` channel, with one thread per issue or item. For high-risk questions, Discord carries only a notice. The owner answers in Orca Desktop or [Orca Mobile](harness/robots#approve-from-a-phone).

For low-risk questions, the owner can also use a Discord card. Orca checks the bridge’s signed, non-audit receipt against the exact pending question before acting. See [Question and deploy approval](harness/robots#question-and-deploy-approval).

Workers make engineering writes through the Octo-Orca GitHub App. GitHub API requests and HTTPS Git pushes use short-lived installation tokens for `octo-orca[bot]`. OpenClaw’s GitHub issue tools and selected scheduled jobs use the separate `octo-openclaw[bot]` App. A separate upstream credential remains in use for OpenClaw project work as the legacy account is retired. Approval labels count when the timeline attributes them to the Owner’s GitHub account.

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
