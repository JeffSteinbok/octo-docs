---
layout: default
title: Issue Lifecycle (retired)
parent: Engineering Harness
nav_order: 1
---

# Issue Lifecycle (retired)

[Octo·Orca](robots) replaces OpenClaw’s Issue Life Cycle (ILC). Jeff’s approval of a written plan for larger issues now happens on the Orca item. Octo·Orca uses the backlog sweep, `orca:*` labels, implementation workers, independent review, and one Discord #coding thread per issue.

## Retirement inventory

- GitHub has 11 historical labels. Planning used `ilc:approved`, `ilc:plan-pending`, `ilc:plan-working`, `ilc:plan-complete`, `ilc:plan-approved` and `ilc:needs-input`. Implementation and review used `ilc:impl-working`, `ilc:impl-complete`, `ilc:pr-draft`, `ilc:pr-review` and `ilc:pr-needs-work`. Keep the label definitions and closed issue history. The #564 inventory found no open issues to migrate.
- The old GitHub Issues webhook delivered to `/hooksproxy/github-issues`. The proxy route, Gateway mapping, transform, and GitHub hook session prefix are retired. During rollout, deactivate the repository webhook if it still exists and verify the public and loopback paths return 404. The Octo·Orca GitHub App and Home Assistant route have independent paths.
- The coding agent’s `issue-lifecycle` skill contained the spawned lifecycle subagent prompt. The root, main and coding instructions now point engineering work to Octo·Orca. The coding agent remains available for direct conversations.
- OpenClaw’s historical issue threads in #coding are archived. The inventory found no active OpenClaw-owned threads with the old `#N — title` naming. Octo·Orca continues posting to its own issue threads through its Discord bridge.
- No OpenClaw cron matched the retired workflow. Approval Gate’s ILC label handler is retired. Its OpenClaw upgrade check remains in use.

## Rollback

Use the pre-retirement revision to restore the removed skill, agent instructions, transform, and Approval Gate package. Remove the disabled `skills.entries.issue-lifecycle` override if restoring the skill. Restore only the backed-up GitHub route and Gateway hook fields, and restore the dedicated webhook secret if it was removed. Rebuild and load the prior Approval Gate package. Run the before/after health checks under the live-change lock and obtain approval for service restarts. Reactivate the matching GitHub webhook last, after checking its target and credentials. Archived Discord threads can be reopened individually if a rollback needs them. Preserve the Orca backlog and thread state.
