---
layout: default
title: Health Check
parent: Engineering Harness
nav_order: 3
---

# 🩺 Health Check

The health check is a regression check for changes to the running system. Large changes to Octo are made as a series of small, named **steps**; the health check snapshots the system before a step, probes it again afterwards, and reports everything that changed without being declared. A step that breaks something is caught before the next one lands, while it is still easy to undo. It is part of the [Engineering Harness](harness).

Take a baseline before the change and verify against it afterward. If a Gateway restart is required, wait for readiness before verifying.

`verify` exits 0 for GO, 1 for NO-GO, and 2 if the tool itself fails. Add `--strict` to treat warnings as NO-GO. A failing `config-backup` job makes verification NO-GO.

Record each accepted finding in `config/healthcheck/accepted.json` with its original `since` date and tracking `issue` number. Healthcheck warns after 30 days so the operator can revisit the finding.

## Routine upgrades

The OpenClaw and macrdp procedures use dedicated profiles. Give `baseline` the approved `--target X.Y.Z`. Keep the timestamped path it prints. Use `--against "$baseline"` for every check, adding `--recovery` to verify the original version. A failed profile baseline stops the swap. GO covers only the automatic checks. Record the skipped manual checks separately, including the Windows result.

- `openclaw-upgrade` uses `wait-ready` and checks the committed trial, Gateway and CLI versions, matching bundled and official packages, loaded plugins, active SDK links and configuration. An unchanged install registry with only derived build metadata differences can warn. Review any update warnings. The profile sends no notification.
- `macrdp-upgrade` uses `verify` directly. It checks the signed app, expected running executable, new PID, version, unchanged plist and IPv4 listener. It does not invoke OpenClaw or authenticate an RDP client.

## What the full check covers

The probes are read-only except the remote-access smoke test, which sends requests that are expected to be rejected:

| Area | Checks |
|---|---|
| Gateway | `/healthz`, `/startupz`, `/readyz` (agent databases, channels, plugin reload, event loop), `openclaw health`, CLI and Gateway versions match in the shell and under the Gateway process environment (`gw.command_cli_version`), stability bundles and memory pressure, listening ports |
| Channels | Each enabled channel configured, running, connected and ready; the iMessage bridge process |
| Hooks | `main` can never be run by a hook; the [remote-access smoke test](external-integrations#verifying-changes); webhook-proxy logs and the absence of the retired GitHub route |
| Plugins | Enabled plugins loaded; degraded plugins or secret owners |
| Agents | Agent list and models, database files present and sane, session counts (if an agent database is refused, its session count drops to zero) |
| Cron | Scheduler on; job errors, especially agent-database admission failures; overdue jobs; failed runs since the baseline |
| Services | LaunchAgents running, plist hashes, program arguments, env key names; the Glances API; the Ardia control socket when the pilot is enabled; the OneDrive app (vault sync); service log errors since the baseline |
| Config | `openclaw.json` hash and a redacted copy; env files as key names and value lengths only; service configs |
| Tailscale Funnel | Tailnet up; Funnel routes, and drift from the declared route inventory |
| Devices | Paired devices, admin count, pending requests, nodes |
| Logs | New Gateway log lines since the baseline, matched against known failure signatures |

## Before and after

`baseline` records an inventory of the system. `verify` takes a new one and sorts every difference into a class:

| Class | Meaning | Result |
|---|---|---|
| telemetry | Values that move on their own: timestamps, process IDs, database sizes, log offsets, service runtime state | ignored |
| expected | Declared in the step's expected-changes file | pass |
| counter | A counter that should never go up went up: cron errors, service restarts, failed deliveries, admin devices | FAIL |
| soft | A change worth a warning, such as a laptop node going to sleep | WARN |
| undeclared | Anything else that changed, appeared or disappeared | FAIL |

Each step declares its expected changes, including whether a restart is expected. Known findings can be recorded before the step.

### Firewall and Code Mode

`sv.firewall` checks that the `net.steinbok.pf` LaunchDaemon loads
`/etc/pf.octo.conf` at startup, that the file contains the Apple and Octo
anchors and that the Octo rules match their recorded checksum. The hourly
connection watcher sends failures to Discord #octo-status. Update its copies
of `connection-watch.py` and `firewall_status.py` in `~/.openclaw/scripts`
together. Update the checksum after intentional rule changes.

For an existing installation that appended Octo rules to Apple's file, run
`scripts/setup-firewall.sh --migrate` once as octo. It asks for the admin
password twice, backs up the old settings, restores stock `/etc/pf.conf`
and starts the boot job with the separate file. It checks the running
firewall, the Octo anchor and the inbound block rule with admin privileges.
If those checks fail it restores the previous settings. Routine checks read
files only and cannot detect changes made solely in the kernel.

When a change affects Code Mode, take a separate baseline with `ag.code_mode` enabled.
The probe uses the installed OpenClaw release to resolve configured model
and scheduled routes. Model-facing rows record activation, harness,
executor and policy source. Headless scripts and trigger gates have their
own executor rows. Reports use opaque route IDs and omit prompts and scripts.
Verification warns on new activation, QuickJS-to-Node changes, or an
unresolved route. If the release changed, verification also sends a short
summary to the status channel.

## After a restart

`wait-ready` polls `/healthz`, then `/startupz`, then `/readyz`, for up to 8 minutes by default (`--timeout` changes this), because an agent database can take minutes to be admitted after a restart. If an agent database is refused, it stops waiting and prints the recovery steps: stop the Gateway (`openclaw gateway stop --force`), back up `~/.openclaw/agents/<id>/agent`, run `openclaw doctor --fix --yes`, then `wait-ready` again. Once the Gateway is ready, it runs the Gateway, channel, agent, cron, LaunchAgent and log checks.

## Reports and secrets

OpenClaw owns scheduled failure notifications, including thresholds, cooldowns,
destinations and opt-outs. Heartbeat Gate adds a
fixed reason to a generic iMessage or Discord alert only when one current failed
run and its pending notification match. Other messages pass through unchanged.
Heartbeat Ops facts and the standalone `health-check.sh` report use the same
categories and mask untrusted job labels. They omit raw diagnostic text.

The main calendar job retries each transient read once after one second.
Timeouts, network failures and HTTP 408, 429, 500, 502, 503 and 504 qualify.
Each attempt has a ten-second limit so all five sources fit within the
120-second run. Only validated results replace the prior files. A failed
write is final. A TripIt HTTP 500 leaves that file in place and the other
four sources can still refresh.

For rollout, use the `cron-failure-report-details` health check. Verify the
managed plugin version and the checkout scripts. Confirm the next natural
failure produces one alert on its existing route without forcing a live send.

Reports go to `~/.openclaw/healthcheck/steps/<step>/`, readable only by the owner (mode 600). The connection watcher uses the timing and lock information in these reports and private active-run markers to identify alerts that overlap a deployment. They never contain secret values: env files are recorded as key names and value lengths, config secrets are redacted, and log samples pass through a redactor.

## Why it exists

On 2026-10-24 a routine Gateway restart left the main agent's database refused. For about 80 minutes iMessage showed typing indicators but Octo never replied. `/readyz`, the Gateway log and the cron state all showed the failure, but nothing was reading them. Replaying that day's log against a baseline makes `verify` fail on exactly those signals.


## Channel outage alerts

The five-minute `readiness-check` cron reads `/readyz` and the Gateway’s default
account status for iMessage, Telegram, and Discord. It keeps reporting
other readiness failures through the cron’s Discord delivery. For a channel
that stays down for 20 minutes, the script sends the owner one alert via the first
working route in this order, iMessage, Discord DM, Telegram. It also
posts to #octo-status when Discord is healthy. A logout alert includes the
relink command. A timestamped logout can qualify on the first run.

The cron batches alerts by recipient, sends a reminder after 24 hours, and
sends a recovery note after 30 minutes of consecutive healthy observations.
A failed or missing observation resets that recovery timer. New down notices
for the same channel and audience are at least six hours apart. Healthy
observations before the initial alert reset the 20-minute outage timer.

The cron keeps delivery state and the latest send errors in
`~/.openclaw/state/readiness-check.json`. It retries failed sends after an
hour and counts timed-out sends as delivered because the transport may have
accepted them. Losing the state file can cause a duplicate alert per audience.
The heartbeat gate reads the same file for channel-health context. The readiness
cron owns alert delivery.

The readiness checker’s dry run shows
which sends are due without sending messages or updating state.
