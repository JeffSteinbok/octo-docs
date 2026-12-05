---
layout: default
title: Engineering Harness
nav_order: 10
has_children: true
---

# 🔧 Engineering Harness

The Engineering Harness is how Octo finds and fixes its own problems. Scheduled checks look for drift and quality issues. Docs validation reports its findings in the weekly job output, and agent review files findings in the maintainers’ issue tracker. Octo·Orca coordinates approved issues through planning, implementation, independent review and deployment. GitHub Issues tracks filed findings and their fixes.

The harness has three parts:

- **Detection** — weekly jobs that report findings ([below](#detection))
- **Fix workflow** — the [Octo·Orca workflow](harness/robots) for approved issues
- **[Health Check](healthcheck)** — a before-and-after regression check for changes to the running system

## Detection

Two checks run as weekly scheduled jobs under the `root` agent. Docs validation reports findings in its job output. Agent review files GitHub issues and skips findings that already have a matching open issue.

### Docs validation

| | |
|---|---|
| **Schedule** | Mondays, 6 AM Pacific |
| **Issue label** | `docs-validate` |

The validator compares the [visibility manifest](about-docs) with the active configuration, exported jobs and service documentation. It can also audit the rendered site.

| Severity | Check |
|----------|-------|
| ERROR | Schema — unknown keys, missing required fields, invalid `docsMode` |
| ERROR | Manifest ↔ config — every plugin in the manifest must exist in `openclaw.json` |
| WARN | Public but disabled — a `public: true` plugin is `enabled: false` in config |
| WARN | Enabled but undocumented — an enabled plugin (other than a model provider) is missing from the manifest |
| WARN / INFO | Retired jobs — a manifest job is absent from the job export (WARN if the job is public) |
| WARN / INFO | Undocumented jobs — an enabled job is missing from the manifest (WARN for `root` or system jobs, and for jobs whose names look like infrastructure) |
| WARN | Services — no local README and not `docsMode: external`; README directory missing from the manifest; local service with no page spec |
| WARN | Rendered site — empty tables, `Unknown` schedule cells, relative links that don't resolve to a rendered page |

The weekly job reports findings in its output.

### Agent review

| | |
|---|---|
| **Skill** | [Agent Review in OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub/tree/main/skills/agent-review) |
| **Schedule** | Sundays, 9 PM Pacific |
| **Issue label** | `agent-review` |

Scans the past week of session trajectories (the recorded tool calls and results of each agent run) and memory files for recurring tool failures, cron errors, user corrections and capability gaps. It files an issue for each significant finding and posts a short summary to #octo-status. An hour later, the issue classification job asks the decision model what kind each new issue is and whether it duplicates an existing one; that check is log-only (see [Decision Models](decision-models)).

---

## Fix workflow

Octo·Orca sweeps the backlog for owner-approved issues and manages planning, implementation and independent review. See [Robots](harness/robots) for approval rules, labels and Discord updates.
