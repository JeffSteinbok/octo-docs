---
layout: default
title: Engineering Harness
nav_order: 10
has_children: true
---

# 🔧 Engineering Harness

The Engineering Harness is how Octo finds and fixes its own problems. Scheduled checks look for drift and quality issues. Docs validation reports its findings in the weekly job output, and agent review files findings in `JeffSteinbok/octo`. Octo·Orca coordinates approved issues through planning, implementation, independent review and deployment. GitHub Issues tracks filed findings and their fixes.

The harness has three parts:

- **Detection** — weekly jobs that report findings ([below](#detection))
- **Fix workflow** — the [Octo·Orca workflow](harness/robots) for approved issues
- **[Health Check](healthcheck)** — a before-and-after regression check for changes to the running system

## Detection

Two checks run as weekly scheduled jobs under the `root` agent. Docs validation reports findings in its job output. Agent review files GitHub issues and skips findings that already have a matching open issue.

### Docs validation

| | |
|---|---|
| **Script** | `tools/docs/scripts/validate_docs.py` |
| **Schedule** | Mondays, 6 AM Pacific |
| **Issue label** | `docs-validate` |

Checks that `config/doc-manifest.json` (the list of what the public docs cover; see [About These Docs](about-docs)) agrees with the live `openclaw.json` config, the exported cron jobs, the `services/` directory and, optionally, the rendered site:

| Severity | Check |
|----------|-------|
| ERROR | Schema — unknown keys, missing required fields, invalid `docsMode` |
| ERROR | Manifest ↔ config — every plugin in the manifest must exist in `openclaw.json` |
| WARN | Public but disabled — a `public: true` plugin is `enabled: false` in config |
| WARN | Enabled but undocumented — an enabled plugin (other than a model provider) is missing from the manifest |
| WARN / INFO | Retired jobs — a manifest job is not in `config/cron_jobs_export.json` (WARN if the job is public) |
| WARN / INFO | Undocumented jobs — an enabled job is missing from the manifest (WARN for `root` or system jobs, and for jobs whose names look like infrastructure) |
| WARN | Services — no local README and not `docsMode: external`; README directory missing from the manifest; local service with no page spec |
| WARN | Rendered site — empty tables, `Unknown` schedule cells, relative links that don't resolve to a rendered page |

The weekly job reports findings in its output. In GitHub Actions, use `--file-issues` to file ERROR and WARN findings with deduplication. INFO findings only appear in the report.

```bash
cd ~/git/octo
python3 tools/docs/scripts/validate_docs.py --render     # build the docs and audit the site
python3 tools/docs/scripts/validate_docs.py --dry-run    # preview issue titles offline
python3 tools/docs/scripts/validate_docs.py --rendered out/docs-site  # check an existing build
```

### Agent review

| | |
|---|---|
| **Skill** | `agents/root/skills/agent-review/` (a wrapper; the shared implementation is in [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub/tree/main/skills/agent-review)) |
| **Script** | `openclaw-hub/skills/agent-review/scripts/agent_review.py` |
| **Schedule** | Sundays, 9 PM Pacific |
| **Issue label** | `agent-review` |

Scans the past week of session trajectories (the recorded tool calls and results of each agent run) and memory files for recurring tool failures, cron errors, user corrections and capability gaps. It files an issue for each significant finding and posts a short summary to #octo-status. An hour later, `agent-review-labels` (`scripts/agent_review_gate.py`) asks the decision model what kind each new issue is and whether it duplicates an existing one; that check is log-only (see [Decision Models](decision-models)).

---

## Fix workflow

Octo·Orca sweeps the backlog for owner-approved issues and manages planning, implementation and independent review. See [Robots](harness/robots) for approval rules, labels and Discord updates.
