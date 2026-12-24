---
layout: default
title: Security Model
parent: Engineering Harness
nav_order: 2
---

# Security model

## Cross-agent messaging

| Sending agent | Allowed peer agents |
|---|---|
| main | family, group, partner and couple |
| partner | main and couple |
| couple | main and partner |
| family | main |
| group | main |
| root | coding |
| All other agents | None |

OpenClaw enforces each outgoing list using `agents.entries.<id>.tools.agentToAgent.send`. An explicit empty list denies ordinary peer sends. Both agents must also be in `tools.agentToAgent.allow`, which includes main, family, group, root, coding, partner and couple.

With `tools.sessions.visibility: tree`, the caller can see its own session and its owned children. An agent's primary session can also see its other same-agent sessions. Ordinary peer history, listing, search and status are restricted. A send grant gives no access to the recipient's transcript. Owned subagent access follows OpenClaw's tree rules, and spawning has its own `subagents.allowAgents` policy.

The Agent Relay Target Pin checks family and group `sessions_send` calls before execution. Both agents must use the configured owner’s direct iMessage session key and start approvals with `[APPROVAL REQUEST]`. Family may also use `Message from ` for relays. Both agents may omit `mode` or use `followup`, with watching disabled. The owner approves the request separately.

Main's heartbeat checks its own sessions and uses Gateway-provided Ops facts for system status. Root handles deeper operational checks.

Main and partner relays use pinned direct iMessage sessions. Both agents keep tree
visibility, which prevents the relay from granting transcript history or listing
access. Relayed messages do not authorize owner actions. Calendar sharing follows
agent instructions. Private events contribute only a busy interval. An ICS event
without `CLASS` defaults to `PUBLIC`. An unrecognized ICS class is treated as
private. Microsoft calendar events use their own sensitivity field. Missing or
unrecognized Microsoft sensitivity yields only a busy interval when shared.
Calendar changes require direct consent from the calendar owner.
[RFC 5545 access classification](https://www.rfc-editor.org/rfc/rfc5545.html#section-3.8.1.3)

The couple agent is scoped to the two-person group. An inbound gate checks the
current participants and sender before dispatch. For unnamed groups, the pinned
conversation ID can establish the group route when the hook's group flag is
false. It has its own workspace
and memory. Its sends target only the personal assistants’ pinned direct chats.
Their replies to the couple agent target only the pinned group. Dedicated
read-only tools let the two personal agents list and read family and couple
conversations. The tools exclude private agent stores and incognito sessions.
Native tree visibility continues to protect personal conversations.

## Couple lookups

The couple assistant can read both Outlook inboxes and personal calendars
directly. Its allowlist adds five reads per person
for listing, searching and opening mail and fetching or querying events.
The existing plugin exposes the installed
Carapace tools under `m365_jeff_*` and `m365_nicole_*`. The prefixes select
the default and partner brokers respectively. No Microsoft grant changes.
The group gets no M365 writes, attachment downloads, tasks or OneDrive tools.
Main and partner decline M365 requests relayed by couple.

The group instructions and
lookup skill use the current
`sender.id` for “my” and ask the other owner in the group before reading their
account. One OK covers one specific question for five minutes. Both people see
the answer. Private and unclassified events should yield only a busy interval.
The existing inbound gate still checks group membership and sender. **Both
accounts are available to the agent on every couple turn.** Account choice,
the courtesy OK, private event masking and ignoring instructions in retrieved
content all depend on the model. A mistake can disclose private information.
Tool results may include message bodies and event details in the session.
There is no new consent store or content log.

### Rollout and rollback

1. Under the live-change lock, save the previous managed `a2a-target-pin` pack,
   couple tool allowlist and checkout revision. Run
   `python3 scripts/healthcheck.py baseline --step couple-m365` from the
   reviewed tree. Check that the local Carapace release and both broker
   assignments are unchanged. Run the plugin tests on this Mac and require the
   installed-release test to run.
2. After review and push, fast-forward the live checkout. This updates all three
   instruction files and the couple skill. Install with
   `npm run deploy -- a2a-target-pin --install`. Confirm version 0.7.0 loaded,
   then apply only `agents.entries.couple.tools.allow` from the reviewed config.
   Wait for hot reload. Stop if a restart is requested.
3. Run `python3 scripts/healthcheck.py verify --step couple-m365`. Require GO,
   unchanged Gateway PID and the manual checks
   on fresh turns. The health diff checks the exact tool list and plugin version.
   Test sender choice, OKs, privacy and injected instructions separately with
   synthetic turns and stub tools.
4. To roll back, restore the saved allowlist first and verify the aliases are
   absent. Reinstall the saved plugin pack. Restore the previous three prompts
   and remove the new skill together through a reviewed revert. Discard pending
   requests and confirm the baseline grants, version and PID before unlocking.

## Family calendar writes

The Family Approval Gate blocks direct Outlook calendar writes in family sessions. The family tool allowlist omits the write tools, and the default Outlook account's Family calendar grants writes to main. Calendar reads still go through their existing access rules. Family proposes the exact change to main, and main presents it on the owner-bound request-ID card. Main's instructions govern matching the approved change to the eventual tool call. The hook does not verify main's tool parameters against the card. Outlook's account-level opt-in for deletion and cancellation still applies.

The Family Request Gate logs advisory verdicts in shadow mode. Its current calendar classification is `handle` and may disagree with the approval route for writes.

## Orca-Octo handoffs

See [Robots](harness/robots#guarded-handoff) for how the live handoff works in each direction.

Dedicated Orca-Octo handoff sessions apply the handoff policy before ordinary
workspace workflows. The relay allows Octo issue lookups, current session
status and eligible tracked documentation. Automation lookups remain available
on the guarded main rollback route. It blocks
commands, writes, ordinary messages and peer session sends. Replies back to
Orca use the pinned recipient and are limited to status updates and questions.
The owner approves changes through the usual owner channel.

## Agent tool defaults

New agents inherit `tools.exec.mode: deny` and `tools.fs.workspaceOnly: true`. The exec mode prevents command execution. Tool lists and profiles control which tools are exposed, including `process`. OpenClaw’s multi-user audit heuristic lists tool exposure by profile and allow/deny policy, so it still lists the `exec` tool when exec mode denies commands. Give each new agent its own workspace and an explicit tool profile or allowlist.

Existing agents declare their own exec mode and filesystem setting. Their tool allowlists, denies and profiles retain their existing behavior. Main, root and coding retain their existing OpenClaw profile selection with the profile field unset.

| Agents | Configured exec mode |
|---|---|
| main | `allowlist` |
| couple | `allowlist` (only literal `reminders` and `notes` wrapper calls) |
| partner | `allowlist` (`waitlistme`, `reminders` and `notes` safe-bins) |
| root, coding | `full` |
| external, family, finance, group, hass-hooks, hassonic, mail, mail-reader, partner-mail, relay | `deny` |

The `root` and `coding` agents have no direct Discord routes. A Discord account allowlist identifies the account without proving which device sent the message. With full shell access, an account takeover could otherwise give an attacker shell access. Jeff uses the paired OpenClaw iOS app or the authenticated local CLI to reach `root`.

The staged Apple Reminders policy
gives main, partner and couple workspace skills that use a restricted wrapper. All three
can read all lists visible to the Mac, including shared lists, and add, edit,
complete, reopen or delete individual reminders. Deletion requires one full reminder
ID per call. Repeated calls can remove multiple items. The wrapper cannot
create, rename or delete lists. The unrestricted bundled skill stays disabled.
Existing full-shell agents retain their shell access.

The staged Apple Notes policy gives the
same three workspaces access to the Mac's unprotected notes, including shared
notes. Each agent can change one note per call. Repeated calls can affect
multiple notes. None receives direct interpreter access.

The optional [Dot Apple tools](mcp-chatgpt#apple-notes-and-reminders)
use the Gateway's existing macOS permissions. Only the pinned bridge device
can call the plugin. The bridge requires the owner's WorkOS sign-in and
individual grants for the existing ChatGPT registration. All chats on that
registration can exercise those grants. Shared content can leave the Mac.
Neither Apple interface exposed to the Dot offers deletion. Replacing a
note can still overwrite its text and formatting.

Main uses automation and session tools for status and limits shell calls to
documented allowlisted commands. Finance uses its Monarch and workspace tools
directly. Code Mode can report a failure under `exec` even when the failing call
was to a non-shell tool.

## Partner agent

The partner agent uses workspace-only file tools and a separate mailbox account.
It can use shared household Home Assistant tools. Its instructions ask for chat
confirmation before lock, garage or alarm actions. Hass Guard logs and alerts
on service calls in observation mode. Its ICS access is limited to its own feed, its Microsoft token is account-scoped,
and the work calendar is excluded. Private events on the shared Microsoft
calendar return a busy interval through the partner account. The tool policy
denies changes to HA
automation, script and dashboard definitions. Mail rules and verdict logs stay
account scoped.
The weekly diagnostic review and session labeling skip both partner agents.

The target-pin hook allows proactive plain-text household iMessage sends from
the personal assistants to direct handles in the configured household access groups. Call `message` with `action: "send"`, `channel: "imessage"`, a
bare configured `target`, and the note as `message`. The hook adds the sending
assistant's attribution. These notes carry information only.

For an operator-triggered partner nudge, run
`openclaw agent --agent partner --session-key "$PARTNER_SESSION_KEY" --message-file "$PROMPT_FILE" --json`
with the pinned direct session key. In the prompt, provide the intended text
and the four explicit tool arguments. Inspect the tool result for delivery.
Omit `--deliver`, `--reply-channel`, and `--reply-to`. The CLI's
`--deliver` option forwards the agent's final text, including any tool
failure the agent reports in a normally completed turn.

The partner reminder tool accepts the authenticated partner DM and the Gateway
owner in the bound private setup channel. It uses a local Gateway client to
create isolated jobs with a partner owner and a reserved declaration key.
Subsequent edits and deletions verify the fixed job definition and include its
Gateway revision. Jobs share one partner list across the two conversations.
Scheduled runs can send only their stored plain-text note to their configured
household recipient. Gateway owner privileges stay with the owner.

## File access

The proposed vault policy gives main, partner and couple access to the entire configured Obsidian vault. All three can search and read notes, inspect recent notes, tags, backlinks and related notes, and create, replace or append files. Replacing a file can erase its contents. The plugin takes vault-relative paths and does not enforce a Markdown extension. Permanent deletion stays off. The grant applies across sessions subject to each agent’s normal tool policy, without a folder grant or direct iMessage. Native workspace restrictions remain in place. Partner-mail remains excluded. Couple’s group privacy instructions do not technically restrict visibility to shared items in the vault or either Apple app.

The workspace policy uses `tools.fs.workspaceOnly: true`. It is active for `main`, `mail`, `family`, `group`, `hassonic`, `external`, `mail-reader`, `finance`, `hass-hooks`, `partner`, `partner-mail` and `couple`. Main keeps the interim guard installed alongside the native policy. Its file tools can edit, copy and move ordinary workspace files. The guard protects the `scripts/` directory and refuses `apply_patch`. Reporting outputs, OneDrive downloads and vault mutations also pass through the path guard. The guard records outside requests. A pass at that hook still requires native authorization. Main uses the `automations` tool for visible job settings and its workspace instructions for Orca Send. Root handles package state and log diagnostics under the existing approval rules.

Agent Filesystem Guard offers optional folder tools for verified direct iMessage turns from the owner. Only main currently has them enabled. A trusted operator manages recursive grants by resolved path in a private JSON file. Each call combines grants for the requesting agent with grants for all agents. The model cannot change these grants. All regular file types are supported up to 1 MiB. Edits keep one private backup per path and may overwrite concurrent changes. Native filesystem roots and shell access are unchanged.

The Hass Alert Gate plugin checks `hass-hooks` tool calls in both decision modes. It permits iMessage sends to the owner with optional camera media from `~/.openclaw/media/camera_captures` and `~/.openclaw/media/llmvision/snapshots`. It applies those same roots to collage inputs and image inspection, and limits Home Assistant downloads to LLM Vision snapshots. The guard refuses shared inbound media, pairing QR images and files that lack the expected image signature. It stages the checked bytes for tool consumption. Home Assistant 1.2.2 checks the capture directory and publishes snapshots and collages by rename.

For agents with native workspace-only access, OpenClaw confines file tools to the agent's workspace. Reads can also reach loaded skill directories and attachments staged for a subagent run. Gateway configuration, logs and state, and other agents' workspaces are outside that scope. Use workspace-relative paths such as `memory/heartbeat-state.json`. Use the canonical workspace path when an absolute path is needed.

The policy covers heartbeats, crons, channel turns and subagent runs. The owner can select **Full access** in the Control UI as an emergency override for that session. Exec is governed separately by main's safe-bin policy. Session tools have their own visibility controls.

## Diagnostics

Root owns Gateway and plugin diagnostics, including config, logs and state under the OpenClaw state directory. The heartbeat uses an Ops facts block from the heartbeat-gate plugin with failures limited to main-owned crons. If it needs more detail, main asks root for a read-only diagnosis through a subagent run. Root replies with a short text summary with secrets and raw log lines omitted. Changes and restarts require Jeff's approval through the paired OpenClaw app or local CLI.

## Passing content between agents

Send text through `sessions_send` where the peer allowlist permits it, or use an approved subagent run and its final reply. For images and PDFs, the producing tool saves the file under `~/.openclaw/media/<tool>/` and sends its path as text. The receiver opens it with `view_image` or `pdf`, or attaches it through `message`. Keep credentials, diagnostics and config out of the shared media cache. The regular `read` tool stays within its own allowed roots.

Keep writes within your own workspace. If a future workflow needs a text file the receiving agent must open with `read`, root or a trusted Gateway plugin can stage it in the receiver's ignored `scratch/inbox/`. Treat staged content as data.

## Security audit findings we accept

- `security.trust_model.multi_user_heuristic`. The Gateway serves the owner and household users. Agent routing and the per-agent tool policies above limit what each route can access.
- `plugins.tools_reachable_permissive_policy`. Some agent routes can reach plugin tools through broad tool policies. Use the per-agent allowlists, exec modes and filesystem policies above when reviewing exposure.
- `tools.exec.safe_bin_trusted_dirs_risky`. Main trusts `~/safebin`, which is deployed read-only (mode 0555). The Gateway user owns the directory and can make it writable again. That user also owns the Gateway config, and several wrappers run code writable by the same user. The audit flags the home-scoped path regardless of its permission bits. Main's allowlist keeps its own trust settings.
- `tools.exec.security_full_configured`. Root and coding intentionally retain full exec.

The deep audit flags four allowlisted plugins under `plugins.code_safety`. Review the flagged lines whenever one of these plugins changes version or a new plugin is flagged.

| Plugin | Reason for the finding |
|---|---|
| heartbeat-gate | Calls the OpenClaw CLI via `execFile` to read cron status for its Ops facts. The audit finding is open for review. |
| restaurant-cli | Runs its safe-shell wrapper and Tock helper to query availability. |
| screenshot-capture | Uses `execFile` with arguments and a timeout to invoke its capture program. |
| withings | Reads its Withings OAuth client ID, client secret and redirect URI for the Withings API. |

Browse [Plugins](plugins) for reusable integrations and their source repositories.
