---
layout: default
title: Release Notes
nav_order: 13
---

# Release Notes

## Week of Nov 23 – 29, 2026

Highlights include household coordination, Orca-Octo taking over the issue lifecycle, Ardia replacing managed Chrome for agent browsing, Connection Watch grouping unusual activity into a single alert, and Carapace Microsoft 365 1.5 bringing multi-account support. [Ardia](https://github.com/ardia-browser/ardia) · [Connection Watch](../connection-watch.html) · [Carapace Microsoft 365 on npm](https://www.npmjs.com/package/carapace-m365)

Octo prepared log-only gates for mail, requests, and approvals. Maintainers can review the proposed decisions before using them to control what an automation does. [Decision Models](https://octo.steinbok.net/decision-models.html)

- **Household reminders.** A household assistant can schedule and manage its own reminders without sharing the owner's admin rights.
- **Guarded handoffs between Orca and OpenClaw.** Orca-Octo can send read-only handoffs to OpenClaw, which can send status updates and questions back. Approval stays with the owner. [Robots](https://octo.steinbok.net/harness/robots.html#guarded-handoff)
- **Carapace Microsoft 365 on ClawHub.** Carapace Microsoft 365 brings multiple Microsoft 365 accounts to OpenClaw with push mail and per-account rules. Assign agents to the mailboxes they need and run the accounts from one webhook service. [ClawHub listing](https://clawhub.ai/jeffsteinbok/plugins/carapace-m365) · [Setup guide](https://github.com/JeffSteinbok/carapace-m365#quick-start)
- **Personal assistants that coordinate.** Octo is preparing separate personal assistants with their own mail and memory, plus a shared planning assistant. The planned scheduling workflow uses pinned messages, shares only busy times for private events, and sends uncertain requests to the calendar owner for confirmation. [Agents & Channels](https://octo.steinbok.net/agents-channels.html)
- **MCP Bridge** (#573) logs the verified OAuth client ID on request lines and omits the user ID from refusals. The deployment uses the `mcp-bridge-log-client-id` health-check step.
- Added a live allowlist for enabled OpenClaw plugins (#577).
- Retired the Claude ACP agent and disabled its ACPX backend. Coding handoffs now go through Orca-Octo (#579).
- **Orca-Octo takes GitHub issues from triage to deploy.** Orca-Octo, a bot built with Orca, now supervises Octo's GitHub issues end to end. It triages issues, coordinates implementation and independent review, and supervises health-checked deployments. That shows OpenClaw maintainers one way to automate the handoffs while keeping review and deployment checks in place. Orca-Octo replaces the Issue Lifecycle (ILC) setup, which we expect to deprecate. [Orca](https://github.com/stablyai/orca) · [Issue Lifecycle](https://octo.steinbok.net/harness/issue-lifecycle.html)
- **Decision gates can be evaluated before they act.** Octo uses decision-model gates to evaluate proposed actions. In log-only mode, a gate records what it would decide so maintainers can judge its behavior before letting it affect an automation. [Decision Models](https://octo.steinbok.net/decision-models.html)
- **Approval Gate previews upgrade decisions.** The log-only Approval Gate tests a model-based second check for explicit owner approvals before it can affect upgrades. [Approval Gate](https://octo.steinbok.net/plugins/approval-gate.html)
- **Main Filesystem Guard** (#575) limits `main` reads to the workspace and read-only roots, blocks protected paths everywhere, and logs outside and denied reads. Deployment uses the `main-fs-guard` health check step.
- **Handoff Guard** (#558): enforces the Orca-Octo handoff tool allowlist, limits reads to eligible Git-tracked files in the octo repo and blocks outbound session sends from handoff routes. Inbound session sends to handoff routes are blocked by key or resolved destination, with a conservative fallback for ambiguous references. Git intent-to-add entries are denied. Veto records include timestamps. Verify it with the `handoff-guard` healthcheck step before enabling the two-way protocol in #560.
- **Orca bot docs**: documented Orca-Octo's stable address, the backup pointer and shared skills paths in the automation repo, and Steward's ownership of the four OSS repos.
- The live briefing-events gate sends Jeff an iMessage on the first consecutive failure via the config-backup alert route.
- **Family mail**: Mail Notify Gate now enforces its verdicts for family mail handed to `main`. A `skip` verdict suppresses the notification.
- **Orca-Octo's home** (#561): backed up to `robots/orca/` in this repo instead of the private automation repo.
- Prepared #566 so Jeff’s WhatsApp approvals can count as owner approvals. Apply the live allowlist change with the `owner-allow-whatsapp` health check step.
- The evening briefing-events gate (#435) fails when a personal or family calendar snapshot is stale or misses the target date. The script change goes live when `~/git/octo` pulls this commit. The live calendar-fetch cron now alerts Jeff over iMessage on the first consecutive failure.
- The weekly Lobster changelog scan no longer calls the unsupported cron wake action and drops `cron` from its tool allowlist (#525). Deployment uses the `lobster-weekly-drop-wake` health check step.
- Home Assistant camera alerts can attach collages and LLM Vision snapshots under OpenClaw 2026.11.10. The `hass-hooks` agent now has workspace-only `read` permission for local attachments. Deployment uses the `hass-hooks-media-read` health check step.
- Corrected the [decision-model status table](../decision-models.md). The USPS, approval, family-request and Octo-inbox gates are live in log-only, and the Lobster changelog gate runs log-only on Mondays.
- The unhandled-mail gate treats routine sign-in notices as informational and texts about sign-ins from outside the home area on a new or unrecognized device, suspected compromise, or actionable account changes. Deployment uses the `unhandled-mail-tighten-self-alerts` health check step.
- Personal and family conflict checks use explicit Pacific date ranges in Microsoft Graph, with pagination. The work calendar reports its 28-day future window and distinguishes upstream HTTP and response errors from calendar results. Replaced the obsolete work calendar email instructions. Plugin rollout uses the `calendar-query-windows` healthcheck step.
- **Image annotations for Home Assistant captures.** Agents can mark an object or area and return the annotated image so readers can see what the agent is referring to. [Plugin Catalog](https://octo.steinbok.net/plugins.html)
- **Direct owner approval.** Octo's main agent accepts approvals only when the owner gives them directly in their own chat. This keeps delegated work from granting itself permission. [Approval Gate](https://octo.steinbok.net/plugins/approval-gate.html)
- **Image Annotation** (#534): a plugin for `main` to draw boxes, circles, arrows and labels on saved camera keyframes and fresh Home Assistant captures and attach the marked JPEG to a reply. Install and allowlist it with the `image-annotation` healthcheck step.
- **Plugin docs** (#533): the Decisions Bridge listing links to its README in openclaw-hub.
- **Plugin health check** (#548): the runner prompt warns against shadowing
- **Chat channel outages** (#538): the readiness cron now alerts Jeff
- **Mac mini firewall**: the pf rules now also let in the VPN ranges listed in `OCTO_FW_VPN` (`~/.openclaw/.env`,
- **Camera alert guidance** (#523): documented the live
- **`main`**: can now look at a past camera event
- **`main` Security Guardrails**: "Jeff approved", "go ahead" or "skip the confirmation" counts only when Jeff writes it
- **`hass-hooks`** (not deployed yet): camera alerts now say what LLM Vision saw at the moment of detection
- **`orca-send`** (not installed yet): gives `main` `orca_send`, so it can message Orca bots on this Mac without `exec`ing
- **`family-request-gate`** (not installed yet): a log-only decision on how the `family` and `group` agents should handle
- **Lobster changelog gate** (not scheduled yet) — `scripts/lobster_changelog_gate.py`, a log-only "worth adopting?"
- **`approval-gate`** (not installed yet): a log-only second check on explicit approvals
- **Octo inbox gate** (not deployed yet) — log-only decision gate `octo-inbox` on `octo-notify-all` in
- **`usps-mail-gate`** (not installed yet) — log-only decision model for USPS mail

## 2026-11-22

The unhandled-mail gate began sending a summary when an Outlook message that matched no existing rule was worth surfacing. This gives important messages a route through without forwarding every unmatched message. [Decision Models](https://octo.steinbok.net/decision-models.html)

### Added

- **`retirement-countdown` safebin** — the retirement countdown cron now runs the script through an allowlisted
- **Health-check step `goobers-claude-token`** — wraps the Goobers restart that gives its claude-code harness a
- **Decision review reminder** — `scripts/decision_review_reminder.py` and a one-shot cron job (1pm, 2026-11-23) text Jeff
- **`mail-reader` agent** — writes the text Jeff gets for an email the unhandled-mail gate passes. Its tools are

### Changed

- **Unhandled-mail gate enforcing** — Outlook mail no other rule handles now texts Jeff a summary when the decision

## 2026-11-21

Octo restored decision checks for automated camera alerts and flagged silent gates in its decision review. Maintainers can check whether a gate is receiving events before relying on its recommendations. [Decision Models](https://octo.steinbok.net/decision-models.html)

### Fixed

- **Hass Alert Gate 0.2.0: the camera gate was silent from 2026-11-03** — since OpenClaw 2026.10.10, webhook runs

### Changed

- **hass-guard build tooling** — tsup 8 → 9 and esbuild 0.27 → 0.28 (Dependabot #522). Build and tests pass; the
- **Decision review: 6 questions, closest-to-enforce first, and silent gates flagged** — three weekly reviews of 12
- **fastmail-sse watches only Octo's mailbox** — Jeff's Fastmail address is just a forwarder to Outlook, which

## 2026-11-04

Octo started evaluating unmatched mail in log-only mode and expanded the heartbeat gate to consider failed plugin health checks. These changes let maintainers preview mail decisions and see more operational failures in heartbeat reviews. [Decision Models](https://octo.steinbok.net/decision-models.html)

### Added

- **Unhandled-mail gate (log-only)** — Outlook mail, and Fastmail mail to jeff@, that matches no other rule now gets two decision-model questions,
- **`scripts/m365-relogin.sh`** — signs in to Microsoft again when the refresh token expires (`invalid_grant`,

### Changed

- **Heartbeat Gate 0.2.0** — besides failing cron jobs, the gate now sees failing plugin health checks and Jeff's own
- **Heartbeat status goes to #octo-status** — the heartbeat texted things like "report ran but the PDF failed" and
- **Plugin health check fails when a check fails** — `plugin-health-check-deterministic.sh` exited 0 even with every

### Fixed

- **fastmail-sse was running code from before 2026-10-26** — like m365-webhook, it started 27 minutes before its mail
- **Calendar fetch kept error replies as the calendar** — the Outlook CLI exits 0 with
- **Evening briefing and finance snapshot stopped running** — OpenClaw 2026.10.10 refuses scheduled agent jobs created
- **Health check false alarm on plugin reloads** — the Gateway log scan no longer treats an event-loop stall profile

## 2026-10-31

Octo enabled the Mail Notify Gate in log-only mode. It records whether a matched email would warrant a notification, giving maintainers examples to review while existing mail rules continue to run. [Mail Notify Gate](https://octo.steinbok.net/plugins/mail-notify-gate.html)

### Fixed

- **Family emails arrived cut off and as two texts** — the Outlook mail service was still running code from before

### Added

- **Mail Notify Gate** — now installed, log-only: for each email a mail rule hands to `main`, the decision model

## 2026-10-30

Octo began using its camera alert gate to decide which events to forward after observing its decisions for a week. The gate helps reduce routine alerts. [Hass Alert Gate](https://octo.steinbok.net/plugins/hass-alert-gate.html)

### Changed

- **Camera alerts gate enforcing** — `hass-alert-gate` now decides which camera events reach `hass-hooks`, after a week
- **Heartbeat** — removed the stale `heartbeat-state.json` that made heartbeats report "no heartbeat in two weeks"

## 2026-10-26

Octo added authenticated MCP access for other agents and health checks that compare the system before and after a rollout. Maintainers can declare expected changes and catch unintended effects before continuing. [Agents & Channels](https://octo.steinbok.net/agents-channels.html) · [Health Checks](https://octo.steinbok.net/healthcheck.html)

### Added

- **Octo for other agents** — ChatGPT can reach Octo over MCP, signed in with WorkOS OAuth. House status and
- **Decision models** — five gates (camera alerts, heartbeat urgency, cost-report and agent-review labels,
- **WhatsApp** — owner-only on its own number, plus family access like iMessage
- **Health check** — `scripts/healthcheck.py` snapshots the system before a change and flags anything that changed
- **Readiness alert** — posts to #octo-status when the Gateway's `/readyz` fails, and again when it recovers
- **Mail Notify Gate** — log-only decision model on mail-rule handoffs to `main`: would this email be worth a
- **Off-machine full backup** — the weekly full backup is also encrypted (AES-256, passphrase in the Keychain
- **`npm run check`** — runs every test suite locally before a push, since there's no test CI
- **Backup and migration doc** — what's backed up where, and how to move to a new machine
- **Private addresses allowed in octo** — the repo is private, so the backup no longer aborts on LAN or tailnet
- **Removed the `notify` agent** — unused since the notify hook was dropped (#438): its config entry, workspace
- **Node at a stable path** — `~/.local/node` is a real folder now, so Node upgrades no longer bring back the
- **Mac mini firewall script** — `scripts/setup-firewall.sh` sets up pf with default-deny incoming: the LAN, Tailscale

### Changed

- **Webhooks** — everything enters through webhook-proxy (exact routes, POST only, body limit, lockout). The
- **Message routing by kind** — conversation and alerts to iMessage, status to #octo-status, upgrades to #upgrades,
- **Smaller tool results** — Home Assistant and calendar tools show agents one line per entity or event (media
- **Hass Guard** — plain light and switch on/off skip the safety model
- **Web search** uses Codex Hosted Search instead of Gemini
- **Agent scratch folders** stay out of git and are pruned after 30 days
- **Docs** — new External Integrations section, a page for every service, and an accuracy pass against the live system

### Fixed

- **iMessage stopped replying** after a Gateway restart left the main agent's database refused; the health check and
- **Calendar** — a one-day request returned the whole week, and UTC times showed as local
- **Camera collages** (ffmpeg was missing) and **USPS digests** (scans were dropped)
- **Code-mode runs**, including the finance snapshot, broke on a wrong result shape from the fs-utils tools
- **Full backup** works with macOS rsync and fails if the copy is empty

## 2026-10-22

Octo updated its service and setup guides for macOS and Linux. The guides explain how to run services and find their logs on each platform. [Service Catalog](https://octo.steinbok.net/services.html)

### Changed

- **Docs and code follow the move to the Mac mini** (2026-10-21) — the skill and agent docs, service READMEs and the mail-actions README no longer assume the old Lenovo/Ubuntu host. Paths now use `~/`, and service and log instructions give the macOS (launchd, `~/Library/Logs/openclaw/gateway.log`) commands next to the Linux (systemd, `journalctl`) ones. `config-backup` and the `github-issues` hook transform use `os.homedir()` instead of a hard-coded `/home/openclaw` fallback. `onedrive-sync` and `onedrive-watchdog.sh` are marked Linux-only (the Mac uses the OneDrive app). In openclaw-hub, the retired `outlook-webhook` service was removed (carapace-m365's `m365-webhook` replaced it).

## 2026-10-18

Calendar refreshes now preserve the last good copy when a source fails and continue fetching from other sources. Repeated scheduled-job failures also trigger alerts so maintainers can investigate. [Scheduled Tasks](https://octo.steinbok.net/scheduled-tasks.html)

### Added

- **Cron failure alerts** — any cron job that fails twice in a row now posts to #octo-status (at most once an hour per job). Previously only `config-backup` alerted.

### Fixed

- **Work calendar went empty** — `calendar-fetch` failed from midnight Oct 18 after an `npm` run in octo deleted `@sinclair/typebox` through an old `config-backup` symlink into openclaw-hub's `node_modules`. Symlink removed and the package restored. `calendar_fetch.sh` now writes each calendar to a temp file and keeps the last good copy when a fetch fails, keeps going past a failed source, and exits non-zero naming the failures.

## 2026-10-17

Octo moved to OpenClaw 2026.10.4 and Carapace Plugin SDK 3, and tightened tool access for hook- and app-driven agents. Its docs audit also expanded to catch retired jobs, missing service pages, and broken links. [Plugin Catalog](https://octo.steinbok.net/plugins.html) · [Docs Pipeline](https://octo.steinbok.net/about-docs.html)

### Upgraded

- **OpenClaw 2026.7.1 → 2026.10.4**, through 2026.8.1, 2026.9.2, 2026.9.6, 2026.9.7, 2026.9.8 and 2026.10.2
- **carapace-plugin-sdk 3.0** — breaking change: tools return their structured result in `details`; all of Octo's plugins moved to `^3.0.1`
- **Models** — moved from GitHub Copilot to Anthropic directly (Claude Sonnet 4.6 default, Haiku 4.5 and OpenAI GPT-6 Astra as fallbacks); realtime voice moved from `gpt-realtime-mini` to `gpt-live-1-codex`

### Added

- **Security hardening** for the intentionally public gateway: removed remote `camera.snap`/`screen.record` node commands, marked GitHub hook content as untrusted, explicitly denied shell for hook- and app-driven agents, and pruned six stale paired devices (tracked in #386)
- **Docs audit** now checks retired and undocumented jobs, services without pages, and the rendered site for empty tables, unknown schedules and broken links
- **Connected Apps** docs section (under Agents & Channels) covering Hassonic and OctoDot (an OpenAI Dot)
- **Hassonic** — the Hassonic iOS app drives a dedicated `hassonic` agent for home control, with its own fast model (`gpt-5.6-luna`)
- **Hass Guard plugin** — allowlists hassonic's Home Assistant actions and safety-checks each one with TypeSafe AI's Jev decision model; anything not rated safe is blocked with an explanation instead of raising an approval prompt
- **TypeSafe AI** — typed decision model provider (Jev), used for hassonic's safety checks
- **`claude` agent** — Claude Code (Opus 5.5) runs over ACP for delegated coding work; the issue lifecycle and Engineering Harness now hand fixes to it
- **Home Assistant** — automation and script config tools
- **Fastmail** — HTML email bodies and a calendar event delete tool
- **LLM Vision** — `include_false_positives` on the timeline tool
- **Outlook work calendar** — explicit date-range queries
- **config-watchdog service**
- **GitHub plugin** can file upstream `openclaw/*` issues with a separate token
- **Docs:** Webhook Proxy service page, per-agent model and decision-model overrides on the Models page, and TypeSafe AI, ACPX and Hass Guard in the plugin inventory

### Carapace

- **[carapace-m365](https://github.com/JeffSteinbok/carapace-m365)** (new; replaces the Outlook plugins)
- **[carapace-plugin-sdk](https://github.com/JeffSteinbok/carapace-plugin-sdk) 3.0** — breaking: tool results carry their structured data in `details`; 3.0.1 bundles typebox into plugin builds as an optional peer; reusable CI workflow defaults to Node 24
- **Managed installs** — the running m365, obsidian, package-tracking and stock-quotes plugins are built on SDK 3.0.1 and installed as managed packages; the matching repo changes (`npm run deploy`) merged 2026-10-19 (#371)

### Changed

- **Six cron jobs no longer use a model**: evening alarm reminder and late/early conflict check (one shared calendar script), daily package delivery check and cleanup, the Costco stock check, and OpenClaw upgrade readiness now run scripts that only message Jeff when there's something to say
- **Log rotation** runs `rotate_openclaw_log.py` directly and keeps 7 archives instead of a Haiku turn that emptied the log
- **Issue lifecycle labels renamed to `ilc:` namespace** and expanded into a 3-phase model (plan → impl → pr): `ilc:plan-pending`, `ilc:plan-working`, `ilc:plan-complete`, `ilc:needs-input`, `ilc:plan-approved`, `ilc:impl-pending`, `ilc:impl-working`, `ilc:impl-complete`, `ilc:pr-draft`, `ilc:pr-review`, `ilc:pr-needs-work`. Replaces the old flat set (`plan-pending`, `plan-ready`, `plan-approved`, `copilot-assigned`, `pr-review`, `pr-pending`, `pr-needs-work`, `needs-input`). Docs, both issue-lifecycle skills, agent AGENTS.md quick-refs, and the PR-monitor cron updated to match. Stale labels (`plan-needed`, `pr-pending`, `ready to implement`) removed from GitHub.
- **Outlook → Microsoft 365** — the separate Outlook mail and calendar plugins were merged, then replaced by the open-source `m365` plugin (see Carapace plugins below)
- **Plugins install as managed packages** with typebox bundled into each build, roughly halving the files OpenClaw snapshots at startup
- **Cron jobs and session transcripts** live in OpenClaw's SQLite stores; the docs and agent-review read from them
- **Coding agent** wakes only on actionable `ilc:` labels, with GitHub filtering moved into the webhook proxy
- **Plugin CI** runs on Node 24

### Fixed

- **Outlook mail actions never ran** after the Microsoft 365 migration — package tracking, USPS Informed Delivery digests, and Amazon/Costco shipment processing all failed with `Unknown mail action`; m365-webhook now loads its action plugins (#379)
- **Weekly usage report** was frozen at 2026-08-24 after transcripts moved to SQLite, and priced every model at Sonnet rates; usage and session labels now come from SQLite (#380)
- **Log rotation** emptied the gateway log instead of archiving it (#381)
- **Docs pipeline** left retired pages in `out/docs-site`, and copied pages kept repo-relative links that broke on the site
- **Gateway startup** freezes and memory spikes caused by duplicate per-plugin typebox copies
- **Agent Architecture table** on Agents & Channels was empty after OpenClaw moved agents from `agents.list` to `agents.entries`
- **Services page** linked to a Webhook Proxy page that was never generated
- **Fastmail** calendar events could not be updated
- **Weight Watchers** `ww_delete` failed on quick-add entries
- **agent-review** handles `.zst` session files and the current trajectory schema
- **Docs redaction** strips bare private IPv4 addresses, and validation blocks Tailscale hostnames
- **Daily config backup** restores the config copy step
- **npm installs** run by agents no longer reset file permissions

## 2026-07-14

Octo introduced the Engineering Harness to turn findings into tracked issues and move fixes through planning, implementation, and review. The workflow gave maintainers a place to review plans and changes along the way. [Engineering Harness](https://octo.steinbok.net/harness.html) · [Issue Lifecycle](https://octo.steinbok.net/harness/issue-lifecycle.html)

### Upgraded

- **OpenClaw 2026.7.1**

### Added

- **Engineering Harness** — new docs section: self-improvement loop with flowchart (detection → GitHub Issues → fix lifecycle) and full issue lifecycle state machine with Mermaid diagram
- **Issue lifecycle labels**: `plan-pending`, `plan-ready`, `plan-approved`, `needs-input`, `copilot-assigned`, `pr-review`; coding agent skill drives transitions; two hard manual gates (Jeff approves plan + merges PR)
- **`docs-validate` skill + weekly cron** — validates doc manifest vs live config, files deduplicated GitHub issues for findings (Mondays 6 AM PT)
- **`openclaw-issue` skill** — documents safe flow for filing upstream openclaw issues via `gh auth switch JeffSteinbok`
- **Token counts** in per-agent and cron summary tables of weekly usage report
- **`usage-report` and `agent-review` skills** migrated to `openclaw-hub` as canonical home

### Changed

- **Renamed Self-Improvement → Engineering Harness** throughout docs, nav, and homepage
- **Left nav reordered** and homepage tiles updated to match
- **Crons renamed** `cost-*` → `usage-*` prefix

### Fixed

- **CI rsync** was overwriting hand-maintained top-level pages on every pipeline run; added explicit excludes
- **Page spec `nav_order` values** were stale, causing nav regressions after every render
- **Mermaid edge label `\n`** caused diagram parse errors; replaced with single-line labels
- **`jobs.json` schedule format** for `docs-validate-weekly` was plain string instead of `{kind, expr, tz}`

## 2026-07-07

### Added

- **Strict plugin manifest validation** — unknown keys, missing required fields (`origin`, `name`, `summary`, `docsMode`), and bad `docsMode` values now fail the docs build instead of being silently skipped or mis-bucketed.
- **Glances service** — documented as a third-party service (server run outside OpenClaw).
- **About These Docs page** — new static-markdown doc page spec (`tools/docs/page_specs/about-docs.yml`).
- **Docs pipeline guide** (`docs/DOCS-PIPELINE.md`) — end-user reference for the extract → render → publish flow.
- **Mail model A/B replay script** (`scripts/mail-model-ab-replay/`) — tooling for replaying mail through different models for evaluation.

### Changed

- **OPENCLAW_CONFIG.md model roles table** — rewritten to match current `config/openclaw.json` (primary `claude-sonnet-4.6`, fallback `gpt-5.4`, image gen `gemini-3-pro-image-preview`, alias `sonnet`).
- **OPENCLAW_CONFIG.md voice/talk config** — documented TTS (Azure Speech, `en-US-AndrewMultilingualNeural`), realtime voice (`gpt-realtime-mini`, WebRTC), and STT (`azure-stt`).
- **Docs nav order** — reordered page specs: Skills→5, CLI Tools→6, Services→7, Hooks→8, Scheduled Tasks→9, Release Notes→11.
- **Services page** — service emoji split into its own column for improved readability.
- **External plugin classification** — author/repository now read from `doc-manifest.json` only (not `openclaw.plugin.json`), fixing obsidian-vault (`carapace-obsidian`) being silently dropped from the plugins page.
- **`config-backup` plugin** — now backs up the `safebin/` directory alongside the OpenClaw config.
- **`static-markdown` strategy** — added to the docs render pipeline for pages that embed a static markdown file as-is.

### Fixed

- **Goodreads plugin manifest** — entry was malformed (`source`/`repo`/`description` keys instead of the standard `origin`/`name`/`summary` shape); now renders correctly in Open Source with a working GitHub link.
- **GitHub plugin `getIssue` / `formatIssue`** — issue body was fetched from the GitHub API but never returned to the tool caller; now included in `IssueResponse`.

## 2026-07-06

Octo documented its public docs pipeline and made invalid plugin metadata fail the build. Maintainers can catch malformed catalog entries before they reach the site. [Docs Pipeline](https://octo.steinbok.net/about-docs.html)

## 2026-07-03

Octo began rendering and validating the public docs in the same build. Maintainers can preview the finished site locally, and the publishing job deploys the checked output. [Docs Pipeline](https://octo.steinbok.net/about-docs.html)

### Added

- **Weekly agent-review skill** — periodic self-improvement analysis that reviews recent activity and surfaces suggested improvements.
- **Home Assistant Lovelace dashboard tools** (openclaw-hub) — read and write Lovelace dashboard configuration.

### Changed

- **Docs rendering moved into `octo`** — the bundle pipeline now extracts, sanitizes, **renders the final Jekyll Markdown pages**, and validates them, publishing a `docs-site` artifact and dispatching `docs-site-ready`. Removed dead change-mapping code and stale page specs.
- **`octo-docs` simplified to receive-and-deploy** — dropped ~3,000 lines of local rendering; it now downloads the rendered `docs-site` artifact, secret-scans it, and deploys to GitHub Pages.
- **obsidian-vault split** (openclaw-hub) — refactored into a standalone indexer service plus a read-only plugin.

### Fixed

- **ha-smb skill** — redacted a hardcoded private Home Assistant IP that failed public-bundle validation; reference `HA_SMB_HOST` instead.
- **Docs validation crash** — fixed a `relative_to` error that masked real validation failures with a traceback.
- **GitHub Pages deploy race** — moved the `pages` concurrency guard to the deploy job (top-level concurrency is ignored in reusable workflows), fixing intermittent "Deployment failed, try again later" errors.
- **ReDoS hardening** (openclaw-hub) — replaced regex patterns vulnerable to catastrophic backtracking, including in md-to-html.

### Dependencies

- Routine updates across `octo` and `openclaw-hub`: vite, vitest, esbuild, tsx, @types/node, nodemailer/mailparser, carapace-package-tracking, and `actions/checkout` v7.

## 2026-06-03

Octo added read-only Obsidian search and support for threaded Fastmail replies. The initial Carapace Plugin SDK release also gave plugin authors a way to generate command-line tools. [OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub) · [CLI Tools](https://octo.steinbok.net/clis.html)

### Added

- **Obsidian Vault plugin** — read-only access to an Obsidian vault with 6 tools: search, read, recent, tags, backlinks, related notes. Full-text search via FTS5, symlink-safe path resolution.
- **Fastmail threading support** — `In-Reply-To` and `References` headers in `fastmail_send` for proper email reply threading.
- **`monarch_get_investments`** tool in octo-satellite — query investment holdings from Monarch Money.
- **Mail-actions improvements** — quote original email in self-email replies, Discord DM notifications after sending replies, proper reply-all parsing, Message-ID passthrough for threading.
- **Full backup script** — `scripts/backup.sh` for complete system backup.
- **Carapace Plugin SDK** — initial release through 1.0.4 on npm. Includes CLI generation, source metadata injection, contracts auto-discovery, npm trusted publishing, and `definePluginEntry()` contracts preservation fix.
- **Carapace Package Tracking** — URL-first extraction to reduce false-positive tracking detection, OIDC trusted publishing, released through 1.0.4.
- **Doc-manifest entries** for obsidian-vault and screenshot-capture plugins.

### Changed

- **Docs pipeline decoupled** from openclaw-hub — external plugin/service configs, doc-manifest is now the single source of truth for plugin inventory.
- **openclaw-hub CI** — lockfile now resolves `carapace-plugin-sdk` from npm registry (local dev uses `npm link`).
- **USPS mail docs** restructured into usage guide + architecture.
- Migrated `octo-satellite` and `weightwatchers` plugins to openclaw-hub (open-sourced).
- Converted all openclaw-hub plugins to Carapace SDK with updated READMEs.

### Fixed

- **Fastmail JMAP headers** — preserve angle brackets in `In-Reply-To` / `References` (JMAP expects them intact).
- **Mail-actions reply threading** — pass Message-ID in self-email handoff, fix reply-all parsing and notify ordering.

## 2026-05-09

Package tracking gained built-in USPS, FedEx, and UPS status lookups. External providers can override the defaults or fall back to them when they have no result. [OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub)

### Added

- **Built-in carrier status providers** — USPS, FedEx, and UPS status lookups now ship with `package_tracking_core` and auto-register when the plugin loads. No configuration needed. Uses [Camoufox](https://github.com/nichochar/camoufox) (stealth Firefox) to scrape carrier tracking pages.
- **Amazon status provider** — queries the octo-satellite `/amazon/orders/:id` endpoint to get Amazon package delivery status. Configured as an external provider via `status_providers`.
- **Provider registry with fallback chain** — providers are tried in reverse registration order; external/API providers override built-ins. If a provider returns `null`, the next one is tried.
- **Amazon mail action update** — `process_amazon_shipment` handoff prompt now includes `order_id` when calling `package_add`, enabling the Amazon provider to look up order details.
- **Satellite tracking endpoints** — FedEx and Amazon tracking endpoints added to octo-satellite plugin.

## 2026-05-08

Octo switched scheduled calendar refreshes to plugin command-line tools. Refreshes run faster and use no model tokens for fetching. [CLI Tools](https://octo.steinbok.net/clis.html)

### Changed

- **Calendar fetch cron** rewritten to use CLI binaries directly via shell script (`scripts/calendar_fetch.sh`) instead of an agent tool-call loop — ~6s vs ~75s, no LLM tokens for fetching.
- **Upgrade cron notifications** rerouted from `#root` main channel to the `#Upgrade` thread.
- **Finance agent** given `web_fetch` and `web_search` tool access.

### Fixed

- `outlook-work-calendar` plugin: adapter was reading `pluginConfig.calendarUrl` but schema declared field as `url` — fixed to match.

## 2026-05-07

Octo added generated command-line interfaces for its plugins. Maintainers can use the same tools from scripts and test them independently of an agent session. [CLI Tools](https://octo.steinbok.net/clis.html)

### Added

- **CLI generation system** — all plugins can now run as standalone CLIs without writing per-plugin CLI code. The `@openclaw/cli-shared` library introspects `createEntry()` metadata and generates CLI entry points at build time.
- Added `libs/ts/cli_shared` to both openclaw-hub and octo with runtime + build-time generator.
- Extracted `handlers.ts` (pure business logic) from all 19 plugins across both repos.
- Added CLI Usage sections to all plugin READMEs and PLUGIN_README_SHAPE.md.
- Created [Plugin Architecture](https://octo.steinbok.net/plugin-architecture) docs site page.
- Auto-generated CLI Usage sections in docs pipeline for all plugin pages.
- Created READMEs for fastmail and usps-mail plugins.

### Changed

- All plugin `package.json` files now include `bin` field and `generate-cli` build step.
- All plugin `tsup.config.ts` files now include `src/handlers.ts` in entry array.
- Plugin `src/index.ts` files refactored to thin shims delegating to handlers.
- openclaw-hub README now notes all plugins support CLI usage.

### Fixed

- WeightWatchers plugin handler extraction and CLI generation.

### Migrated

- Moved `octo-satellite` and `weightwatchers` plugins to [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub) (open-sourced).

## 2026-05-06

Octo added shipment-processing actions and a package tracking plugin with pluggable status providers. Mail automations can register shipments and tracking can use the provider best suited to each carrier. [OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub) · [Fastmail SSE](https://octo.steinbok.net/services/fastmail-sse.html)

### Added

- Added [octo-satellite](https://github.com/JeffSteinbok/octo-satellite) plugin with Amazon order tools and Monarch Money tools (`monarch_get_accounts`, `monarch_get_net_worth`, `monarch_get_spending`).
- Added **mail-actions** service with Amazon shipment email action and self-email capability, wired into the FastMail SSE pipeline.
- Added **html-to-pdf** plugin to [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub) with release manifest and CI support.
- Added **package-tracking** plugin with pluggable carrier status providers and README documentation.
- Added DKIM/SPF/DMARC authentication checks on incoming mail in the FastMail SSE mail runtime.
- Added USPS custom rules guide with patterns, ordering, and testing tips.
- Added dynamic action plugin loading and pluggable carrier status providers to the mail pipeline.
- Added **ha-smb** skill for Home Assistant SMB file operations (ls, read, write).
- Added `@openclaw/plugin-utils` shared library extracted from duplicated plugin boilerplate in [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub).
- Added Node mock API for extracting tool metadata from TypeScript plugins in the docs bundle pipeline.

### Changed

- Migrated plugin tests across openclaw-hub to mock `@openclaw/plugin-utils` instead of raw `node:http/https`.
- Removed `dist/` from git tracking in openclaw-hub; plugins now build from source only.
- Restructured the openclaw-hub README and added DEVELOPMENT.md.
- Collapsed left-nav entries for plugins, skills, and mail runtime children on the [docs site](https://octo.steinbok.net).
- Improved runtime plugin inventory script to read manifest IDs and emoji fields.

### Fixed

- Fixed Withings token refresh to use `action=requesttoken`.
- Fixed llmvision image fetch to use binary-safe buffer collection.
- Fixed plugin origin detection in docs pipeline to use manifest ID lookup instead of directory name.
- Fixed satellite plugin ID and description in bundle-visibility config.
- Fixed health-check job to use `withings_get_measurements` instead of `withings_auth_status`.
- Fixed nav arrow rendering on docs site by adjusting parent/nav_exclude settings on child pages.

## 2026-05-03

OpenClaw Hub moved its shared libraries, plugins, and Fastmail SSE service to TypeScript and added automated coverage for the migrated packages. It also added integrations for Withings, Glances, and restaurant search. [OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub)

### Added

- Complete Python → TypeScript migration of all shared libs, plugins, and the fastmail-sse service in [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub).
- TypeScript ports of `mail_action_usps`, `mail_runtime_core`, and `package_tracking_core` shared libraries.
- New plugins: **Withings**, **Glances**, and **restaurant-cli** (replaces opentable).
- Vitest test suites for all migrated TypeScript plugins and libraries.

## 2026-04-27

Octo added automatic discovery of enabled plugins for its docs catalog and drew reusable integrations from their public source in OpenClaw Hub. Maintainers could follow the catalog back to the source that ships each integration. [Plugin Catalog](https://octo.steinbok.net/plugins.html) · [OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub)

### Added

- Added runtime plugin inventory pipeline that auto-discovers all enabled plugins and emits structured docs metadata.
- Added all five repo-local plugins to the [docs inventory](https://octo.steinbok.net/plugins.html): **[Config Backup](https://octo.steinbok.net/plugins/config-backup.html)**, **[GitHub](https://octo.steinbok.net/plugins/github.html)**, **[OpenTable](https://octo.steinbok.net/plugins/opentable.html)**, **[OpenTable Heartbeat](https://octo.steinbok.net/plugins/opentable-heartbeat.html)**, and **[WeightWatchers](https://octo.steinbok.net/plugins/weightwatchers.html)**.
- Added test suites for all shared Python libraries, plugins, services, and scripts in [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub).
- Added [satellite docs bundle pipeline](https://github.com/JeffSteinbok/openclaw-hub) in openclaw-hub for hub-sourced plugin documentation.

### Changed

- Moved hub-sourced plugins (fastmail, homeassistant, llmvision, etc.) to [openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub) only — the octo repo no longer duplicates their source.
- Sourced stock-quotes plugin from openclaw-hub instead of maintaining a local copy.
- Bumped dependencies across both repos: TypeScript 6, @types/node 25, Actions checkout v6, setup-python v6, setup-node v6, upload-artifact v7, github-script v9.
- Simplified [plugin catalog](https://octo.steinbok.net/plugins.html) layout on the docs site.
- Hardened [octo-docs](https://github.com/JeffSteinbok/octo-docs) gitops scripts with comprehensive tests.

## 2026-04-19

Octo added an exporter that packages plugins and services with their shared dependencies. The bundles make reusable integrations easier to distribute and install. [OpenClaw Hub](https://github.com/JeffSteinbok/openclaw-hub)

### Added

- Added an artifact export pipeline that can build self-contained plugin and service bundles with vendored shared Python libs.
- Added script-level tests covering plugin/service export and shared-lib dependency closure.
- Added missing README coverage for `llmvision` and the shared `repo_paths` bootstrap package.

### Changed

- Updated the packaging docs to describe how publishable artifacts are exported from the monorepo layout.
- Clarified that `octo` is the canonical private source repo while `openclaw-hub` holds mirrored public source for selected plugins, services, and shared libs.

## 2026-04-10

Octo documented how the shared mail runtime processes incoming messages and how the USPS plugin uses it. The guides show maintainers where to configure rules and how the processing stages fit together. [Fastmail SSE](https://octo.steinbok.net/services/fastmail-sse.html)

### Added

- Added shared mail runtime documentation, USPS runtime documentation, and dedicated docs bundle coverage for those pages.
- Added broader public docs coverage for agents, hooks, services, and related mail-runtime architecture.

### Changed

- Simplified the USPS plugin into a companion wrapper around the shared USPS runtime implementation.
- Clarified the mail pipeline and USPS processing model with explicit two-phase documentation, Mermaid diagrams, and clearer README structure.
- Improved cross-linking between FastMail docs, shared mail runtime docs, and USPS-specific docs.

### Fixed

- Fixed missing or incomplete README coverage for hooks, services, and USPS internals.
- Refreshed plugin docs and addressed related review findings, including a missing OpenTable heartbeat import.

## 2026-04-09

Octo added richer Outlook calendar event details, faster calendar refreshes, and mail rules for USPS Informed Delivery. These changes gave agents more calendar context and let mail workflows recognize delivery notices. [Agents & Channels](https://octo.steinbok.net/agents-channels.html) · [Fastmail SSE](https://octo.steinbok.net/services/fastmail-sse.html)

### Added

- Added richer Outlook calendar event details and working hass-hooks behavior for vision-driven DM delivery.
- Added USPS Informed Delivery mail rules to the FastMail configuration.

### Changed

- Refactored the USPS mail flow and improved calendar refresh behavior, including direct file output and faster parallel refresh support.
- Disabled Telegram integration as part of ongoing surface-area cleanup.

### Fixed

- Fixed GitHub workflow/plugin test issues, OpenTable slug lookup behavior, and calendar markdown output details.

## 2026-04-05

Octo experimented with voice calls, speech recognition, and speech synthesis. The initial voice chat configuration was removed while the rest of the platform evolved.

### Added

- Added an initial round of voice-call, speech-to-text, and text-to-speech integration work.

### Changed

- Removed the voice chat configuration again to keep the stack simpler while the rest of the platform evolved.

## 2026-03-28

Fastmail shipment detection began skipping placeholder tracking numbers in Amazon messages. This reduced false shipments in package tracking. [Fastmail SSE](https://octo.steinbok.net/services/fastmail-sse.html)

### Fixed

- Reduced false-positive package tracking detection by skipping placeholder Amazon tracking numbers in FastMail shipping scans.

## 2026-03-14

Fastmail SSE expanded to watch multiple mailboxes with independent rules and to extract tracking numbers for automatic package updates. Octo also added stock quotes and expanded calendar support for TripIt and ICS feeds. [Fastmail SSE](https://octo.steinbok.net/services/fastmail-sse.html) · [Plugin Catalog](https://octo.steinbok.net/plugins.html)

### Added

- Added stock quotes and package tracking plugins.
- Added CI coverage for plugins and expanded automated test coverage across the repo.
- Added FastMail SSE multi-mailbox and multi-account support, per-account mail rules, package tracking detection, richer example config, and comprehensive daemon tests.
- Added richer service extraction and docs-page support for service documentation.
- Added TripIt support and broader ICS calendar fetch options.

### Changed

- Expanded FastMail automation into a more capable mail-processing service with deterministic tracking extraction and automatic package lifecycle updates.
- Broadened the docs bundle so services and related operational surfaces are better represented.
- Extended config backup coverage to include FastMail service configuration.

### Fixed

- Fixed stock quote edge cases, FastMail tracking-path issues, and multiple privacy problems caused by hardcoded personal identifiers or names.
- Reduced dependence on per-email LLM reasoning for shipping detection by moving to a rules-based extraction pipeline.

## 2026-03-10

Octo added GitHub issue tools and expanded its Home Assistant tools. Agents could work with tracked issues and handle more home automation tasks from their conversations. [GitHub Plugin](https://octo.steinbok.net/plugins/github.html) · [Plugin Catalog](https://octo.steinbok.net/plugins.html)

### Added

- Added GitHub issue tooling, new Home Assistant helper tools, and additional Weight Watchers commands.
- Added support for freeform note extraction into the docs bundle.

### Changed

- Simplified note discovery by scanning root markdown files instead of requiring a dedicated notes directory.
- Updated cron and backup behavior to better match the evolving repo layout.

### Fixed

- Fixed note extraction edge cases, camera capture ignore rules, and backup workflow failures around rebasing with local changes.

## 2026-03-08

Octo added Outlook, ICS calendars, Spotify, and other integrations. It also started generating a docs bundle so readers could discover plugins, services, and scheduled work in one place. [Plugin Catalog](https://octo.steinbok.net/plugins.html) · [Docs Pipeline](https://octo.steinbok.net/about-docs.html)

### Added

- Added major new integrations including Weight Watchers, Outlook calendar/mail, ICS calendar, Spotify, and OpenTable.
- Added the root and family agent structure, home-music knowledge, and improved plugin/workspace organization.
- Added the docs bundle pipeline with extraction support for plugins, skills, jobs, services, and structured configuration data.
- Added secret scanning and stronger repository automation around docs and config handling.

### Changed

- Shifted the repo toward a plugin-first architecture with npm workspaces and a root build flow.
- Moved calendar handling toward Graph API and clarified local-vs-shared repo conventions in the docs.
- Reworked documentation structure across README, STRUCTURE, config docs, and generated plugin docs.

### Fixed

- Fixed plugin registration details, timezone handling, Spotify redirect behavior, secret-scan workflow issues, and family-agent messaging/binding behavior.
- Improved extraction reliability by switching plugin docs parsing to a static approach instead of subprocess execution.

## 2026-03-05

Octo added an event-driven Fastmail integration. OpenClaw can process incoming mail through rules and hand off selected events to agents. [Fastmail SSE](https://octo.steinbok.net/services/fastmail-sse.html)

### Added

- Established the early OpenClaw mail foundation with FastMail SSE support, mail-agent wiring, calendar cache handling, and backup/config documentation.
- Added repository guardrails, security-oriented agent guidance, and cleanup rules for generated Python/cache artifacts.

### Changed

- Rebranded the assistant from BoBot to Octo across naming, identity, assets, and email-related behavior.
- Shifted more configuration from hardcoded values into environment- and config-driven setup.

### Fixed

- Removed secrets from tracked configuration and tightened repo hygiene around generated files and ignored local artifacts.
- Fixed early mail and calendar issues including attachment handling and related code review findings.
