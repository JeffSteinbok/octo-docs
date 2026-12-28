---
layout: default
title: MCP Bridge
parent: Services
nav_order: 4
---

# MCP Bridge

> **Source:** [openclaw-hub/services/mcp-bridge](https://github.com/JeffSteinbok/openclaw-hub/tree/main/services/mcp-bridge)

The OAuth-protected MCP server behind the Octo MCP, which lets other agents, such as OctoDot in ChatGPT, use Octo through a few tools defined in its tool configuration. Every request needs a WorkOS AuthKit access token for the owner's account, checked before the request body is read. On the Mac mini it runs from the LaunchAgent `com.octo.openclaw.mcp-bridge`.

## Features

- Streamable HTTP MCP, stateless, at `https://<funnel-host>/mcp`
- OAuth 2.1 resource server: protected resource metadata (RFC 9728), and AuthKit's authorization server metadata proxied for clients that look for it on this origin
- Access tokens checked for JWKS signature, issuer, audience (the MCP URL), expiry, and a one-person allowlist
- Fails closed: refuses to start without an issuer, resource URL and valid tool definitions; never serves `/mcp` unauthenticated
- Tools defined in config, split by risk: direct, condensed reads (`house_status`, `calendar`); `control_house` (changes the house, confirmed in ChatGPT); `send_message` (iMessage or Discord to named destinations, confirmed in ChatGPT); `set_reminder` (one-shot message to Jeff); `ping`
- The bridge verifies AuthKit access tokens and applies tool grants by verified OAuth client ID. Signed-in clients with missing or unlisted IDs can only call `ping`. The bridge owns the Gateway pairing used by ChatGPT.
- MCP server instructions tell the client what Octo can and can't do
- Paired with the OpenClaw Gateway as its own device (`operator.read` + `operator.write`, no admin); the shared Gateway token is used once to pair and never stored
- Host header allowlist, POST only, 1 MiB body limit

## Tools

House and calendar reads use the limited `external` agent's tool policy. House changes go through Hass Guard. The bridge handles messaging through the Gateway and handles Dot context and vault reads locally.

| Tool | Kind | Action | What happens |
|---|---|---|---|
| `house_status` | read-only | `invoke` | `hass_state_list` for lights, covers, climate and media players, condensed (`home-assistant-status`); network-gear status lights are ignored |
| `calendar` | read-only | `invoke` + `dateRange` | `ics_calendar_fetch` (Personal, Family, TripIt) and `outlook_work_calendar_fetch`, merged and sorted (`calendar-events`) in Pacific time |
| `control_house` | changes things | `ask` or direct Gateway invocation | Accepts a plain-English `request` or the exact `entity_id` and `action` pair for the Christmas tree switch. Both forms use the `external` agent and Hass Guard. |
| `send_message` | sends things | `send` | Direct Gateway `send` to a named destination from the private destinations file; no AI involved |
| `set_reminder` | schedules a message | `reminder` | One-time text to Jeff, defaulting to iMessage |
| `ping` | read-only | built in | Reachability |
| `sync_context` | writes data | `context` | Validates and saves incremental Dot updates in a separate local store |
| `context_sync_status` | read-only | `context` | Last successful sync and outstanding conflict IDs and revisions |
| `get_context_updates` | read-only | `context` | Approved changes after an opaque cursor, including expiry and revocation deletes |
| `vault_search` | read-only | `vault` | Search note paths and Markdown text for a literal phrase |
| `vault_read` | read-only | `vault` | Read the beginning of one note by vault-relative path |

### Private tool grants

In the tools JSON, `clientTools` maps each verified OAuth client ID to its individual grants. Each grant covers every chat using that registration. Two optional top-level arrays restrict these grants. Each array replaces its own default.

- `privateTools` lists the tools that require an eligible client. It defaults to `vault_search`, `vault_read`, the five optional tools below and the ten Apple tools. Each name must match a defined tool. The built-in `ping` cannot be private. With `[]`, any registration can receive any defined tool through `clientTools`. The separate owner checks still apply.
- `privateToolClients` lists eligible registrations. It defaults to the original Dot registration alone. Each ID must be a nonblank string matching a key in `clientTools` exactly. Listing a client grants nothing by itself. With `[]`, no registration can receive a private tool.

This example uses placeholder IDs for a bridge with two vault tools and a calendar. Only the first registration may receive either vault tool. For the full bridge, omit `privateTools` to keep all 17 defaults or include every name you want to protect.

```json
{
  "privateTools": ["vault_search", "vault_read"],
  "privateToolClients": ["dot-client-id"],
  "clientTools": {
    "dot-client-id": ["ping", "vault_search", "vault_read"],
    "second-client-id": ["ping", "calendar"]
  }
}
```

Startup and SIGHUP validate all three fields together. Remove a client's private grants when removing its eligibility. Failed reloads keep the previous policy. SIGHUP uses the running tool definitions, so changes to definitions require a restart.

### Staged Dot tools

The source config leaves these five tools disabled. They are private by default and always require exactly one allowlisted owner. The bridge validates the four calendar sources. Handler audits record client, origin, tool, outcome and a correlation ID. Keep payloads and errors out of logs.

- `find_free_time` reads all four fixed calendars through `external` using the hub plugins’ availability mode. It requires a complete, fresh response for each date range. The ICS host timezone must be Pacific. An unsupported recurrence, missing plugin support or incomplete feed prevents suggestions. The normal `calendar` listing is unchanged.
- New `set_reminder` jobs carry a digest of the verified account and registration. `list_reminders` reads only their pending jobs. `cancel_reminder` retires one job and `reschedule_reminder` moves its time while preserving the ID, text and route. Both refuse claimed or uncertain jobs. Legacy records still deliver but remain hidden. No list integration or hard delete.
- `package_status` opens the owner queue read-only. It queries active parcels in the primary mailbox store directly because the writer initializes tables. No shared fallback, notification job, carrier lookup or context feed participates. The mailbox can contain shipments addressed to others.

See ChatGPT examples for input and output limits.

#### Rollout after separate approval

Use the healthcheck process for each step. Hold the live-change lock through GO or recovery. Save the baseline path and private rollback copies of the installed plugins, app, tool file and plist. Run `python3 scripts/healthcheck.py baseline --step <step>` before each change and `verify --step <step>` afterward. Use `wait-ready --step <step>` after a restart.

1. `mcp-744-calendars` covers the reviewed ICS and work plugins. Verify the installed artifacts against the approved hub revision, let hot reload settle and check busy coverage under the unchanged policy. Keep availability off until all four sources work.
2. `mcp-744-bridge` installs the staged app and definitions with all five grants absent. Restart only `com.octo.openclaw.mcp-bridge`. Confirm the eleven prior grants and denied calls.
3. `mcp-744-grants` covers only explicitly approved additions. Atomically replace the tool file, send SIGHUP, confirm the reload and refresh ChatGPT. Verify the approved subset and manual checks. This grants no additional context sources.

On failure restore the previous grants and confirm reload. For installation failures restore the previous app, definitions and plist together, restart the bridge and restore affected plugins. Preserve the current reminder queue, delivery claims and private stores. Verify against the saved baseline and confirm the original grants before unlocking.

### Apple tools

The ten Apple tools start disabled for every registration. Like the five optional grants above, they are private by default and always require exactly one allowlisted owner. A signed-in client cannot substitute an account, command, action or recipient. The bridge and the private Gateway plugin validate the same schemas at both ends of the existing WebSocket connection. No shared token, exec grants, new agent tools or new macOS permissions are involved.

The plugin uses the Gateway's access to Apple Reminders and Notes. It invokes only the reviewed safe bins. Notes requires a unique upgraded account named iCloud, keeps supplied text on stdin, escapes HTML and refuses locked notes. Appending reuses existing HTML and appends escaped text. Replacing loses formatting. Neither mode accepts notes with attachments. Changes can race collaborators. The Reminders CLI receives individual arguments and operates on lists visible to this Mac, including shared lists. The bridge's separate one-shot message queue is unaffected. Never log arguments, results, raw errors or device secrets. A timeout or invalid response can follow a successful write. Check state before retrying.

#### Apple rollout and rollback

After independent review and explicit owner approval of the reviewed revision, installation, bridge restart, registration-wide grants and test writes, use Node 24 from the approved Octo checkout. No hub change is needed. Use `umask 077` and `save=$(mktemp -d "$HOME/.openclaw/apple-798.XXXXXXXX")` for the private rollback directory. Run each command only if the previous one succeeded.

1. Run `npm run check`, `npm run deploy -- dot-apple` (pack only) and `services/mcp-bridge/build.sh "$save/stage"`. Verify the package, tests and `dist/vault.py`. Acquire `mkdir ~/.openclaw/healthcheck/live-change.lock`. Hold through GO or recovery. Confirm the LaunchAgent still uses `~/.openclaw/mcp-bridge-app`, `~/.openclaw/mcp-bridge-tools.json` and the default device directory, and that the subject allowlist contains just the owner. Save the app, tools, plist, Gateway config and last-good copy, plugin registry and Notes wrapper privately. Expect no existing dot-apple install or pin. Compare the installed Reminders wrapper with `config/safebin/reminders`. Stop on drift.
2. For **each** of the following three steps run `python3 scripts/healthcheck.py baseline --step "$step"` immediately before changing anything for that step. Save the printed baseline path, including `gateway_baseline` for the first step. Afterwards require GO from `python3 scripts/healthcheck.py verify --step "$step"` and complete its manual checks under `config/healthcheck/steps/` before continuing.
3. **mcp-798-gateway**. After the verified push, check the live checkout at `~/git/octo` for drift. Temporarily run `chmod u+w config/safebin config/safebin/notes` there for `git pull --ff-only`, then `chmod a-w config/safebin/notes config/safebin`. Verify the reviewed revision. Temporarily enable owner write on `~/safebin` and its `notes` file, run `install -m 0555 config/safebin/notes ~/safebin/notes`, and restore both to 0555. Restore permissions even on error. From `~/.openclaw/secrets/mcp-bridge` use `jq -er '.deviceId | select(test("^[0-9a-f]{64}$"))' device.json > apple-device-id` with mode 0600. Check it matches the paired bridge. From Octo run `openclaw plugins install "npm-pack:$PWD/out/plugin-packs/dot-apple.tgz" --force`. Merge only the added `dot-apple` allow entry and enabled flag from `config/openclaw.json` if missing, validate with `openclaw config validate`, and let hot reload settle. Use `python3 scripts/healthcheck.py wait-ready --step mcp-798-gateway --no-verify` before verification. No Gateway restart. Stop on any permission prompt.
4. **mcp-798-bridge**. Set `tools="$HOME/.openclaw/mcp-bridge-tools.json"`, `app="$HOME/.openclaw/mcp-bridge-app"` and `service="gui/$(id -u)/com.octo.openclaw.mcp-bridge"`. Run `node services/mcp-bridge/prepare-apple.mjs "$tools" > "$save/disabled.json"`. Compare grants with the saved copy, including any active item 744 grants (16 total observed during preparation, 11 in the repository). Never overwrite those grants with repository defaults. Copy only `dist`, `package.json` and `node_modules` from `$save/stage/services/mcp-bridge` into a fresh sibling app directory (0700). Rename the old app aside and the new one into place. Install the disabled file via `install -m 600 "$save/disabled.json" "$tools.new" && mv "$tools.new" "$tools"`. Restart only the bridge with `launchctl kickstart -k "$service"`. Check the prior tool set, 401 and denied Apple calls.
5. **mcp-798-grants**. Use only explicitly approved names from the following command. Compare the diff to ensure only the agreed names were appended to the existing Dot registration. The helper refuses unexpected definitions, clients or rollout order.

```bash
node services/mcp-bridge/prepare-apple.mjs "$tools" \
  apple_reminder_lists apple_reminders apple_reminder_add apple_reminder_edit \
  apple_reminder_complete apple_reminder_uncomplete apple_notes apple_note_read \
  apple_note_create apple_note_edit > "$save/granted.json"
install -m 600 "$save/granted.json" "$tools.new" && mv "$tools.new" "$tools" && launchctl kill SIGHUP "$service"
```

Confirm “reloaded client grants” in the bridge log. Refresh ChatGPT, check the approved subset and test only agreed disposable writes. Leave Grocery List read-only during validation. Verify logs contain only metadata and outcomes. Release the lock with `rmdir` after verification.

**Rollback.** Stop on any failure. For a grant problem atomically restore the disabled file, send SIGHUP, check the reload, refresh and verify against the grants baseline. For full recovery remove the new device pin to block further calls, restore the prior app and original tools together, check the unchanged plist and restart only the bridge if replaced. Uninstall the new plugin with `openclaw plugins uninstall dot-apple --force`, restore saved configuration, last-good file and Notes wrapper with their original modes, and verify the registry and hot reload. Run `python3 scripts/healthcheck.py verify --step mcp-798-recovery --against "$gateway_baseline"` against the initial baseline. Confirm the original grants before unlocking. Preserve current pairing, delivery claims and private stores. Rolling back software cannot undo Apple writes. Reconcile disposable records in the Apple apps with the owner.

### Private Dot extension

The ChatGPT setup guide describes daily use. The source config grants context tools only to Dot. By default they use ordinary `clientTools` grants. Clients with `sync_context` share a store, entry IDs and the `dot-chat` and `dot-note` source labels. Clients with `get_context_updates` see the same approved feed. Granting tools does not opt in new sources.

No context handler asks an agent, invokes a Gateway tool or changes Octo memory. For incoming facts and preferences the bridge searches the main agent's MEMORY.md and Markdown memory notes locally for matching topics. It compares normalized values, so paraphrases can be missed and older notes can raise false alarms. Content filters are heuristic. Send only non-sensitive, single-topic summaries.

SQLite transactions in the private `~/.openclaw/dot-context` directory preserve revision history for the latest update of each ID, including tombstones. A disputed correction keeps the prior accepted version alongside the conflict. Expired text disappears from queries immediately and is cleared on the next sync. Reuse stable IDs because the store permits 2,048 distinct IDs including tombstones. Main can use `dot-context-search tea` or a local job can import `searchContext(query)` from `dist/context-search.js`. Results are labelled untrusted data and never authorize actions.

The generic bridge lives in openclaw-hub. Run `services/mcp-bridge/build.sh <new-staging-directory>` from Octo with Node 24 and a warm npm cache. The script exports a pinned bridge revision from a local clone (override with `HUB_REPO`), applies the private registration patch and runs the TypeScript build and complete bridge tests offline. When updating the pin, review the patch against upstream and rerun the suite.

The private LaunchAgent build uses `dist`, `package.json` and `node_modules` from the staged `services/mcp-bridge` directory under `~/.openclaw/mcp-bridge-app`. The generic build alone cannot load these tool definitions. Keep the previous build, plist and tool file together for rollback. Treat installation, restart and grants as one approval-gated rollout. Check the bridge with step `mcp-dot-context` and the main-only search command with `main-dot-context-search`. Restore the prior files and grants on failure and verify recovery. Preserve the separate SQLite store.

### Obsidian vault reads

By default both vault tools require [private tool grants](#private-tool-grants). The Dot instructions cover trust and privacy.

The bridge uses `/usr/bin/python3` in isolated mode to open paths relative to directory descriptors under the configured vault folder. It opens each component with symlink following disabled. All categories of UTF-8 `.md` notes are eligible. The reader skips the `.obsidian` app directory, AppleDouble sidecars, links and non-notes such as settings or plugin data that can hold tokens. Notes themselves can contain secrets. No index, Gateway call or agent participates.

Search accepts a literal phrase of up to 160 characters and returns at most 20 matches with filename titles and 240-character snippets. Reads accept an exact relative path of up to 1,024 UTF-8 bytes and return up to 32 KiB of text. Both mark partial results with `truncated`. Scans can be incomplete if files are unavailable or the 12-second scan budget expires. The bridge allows two concurrent vault calls and stops a helper after 15 seconds. Audits omit arguments and results.

**Rollout after approval**

1. Run `services/mcp-bridge/build.sh <new-staging-directory>` from the frozen revision with Node 24. Require all tests to pass. Check the staged `dist/vault.py` is present. Confirm the existing private LaunchAgent and nine prior grants match the base. Resolve any drift before proceeding.
2. Hold the live-change lock through verification or recovery. Run `python3 scripts/healthcheck.py baseline --step mcp-dot-vault` before touching the installation or the LaunchAgent's `MCP_BRIDGE_TOOLS` path. Record the baseline path. Save private copies of the current app, tool file and plist.
3. Install staged `dist`, `package.json` and `node_modules` under `~/.openclaw/mcp-bridge-app` and the reviewed tool file together. Restart only `com.octo.openclaw.mcp-bridge`. Require GO from `python3 scripts/healthcheck.py verify --step mcp-dot-vault` and complete the manual checks. Refresh the connector.
4. On failure restore the previous app and tool file together, check the original plist and restart the bridge. Verify the prior tool list and run `python3 scripts/healthcheck.py verify --step mcp-dot-vault --against "$baseline"` against the saved baseline. Require GO. Leave Gateway pairing, context stores and the vault untouched.

### Outbound consent and maintenance

The hourly LaunchAgent template lives beside this README. After independent review and explicit rollout approval, use health check step `mcp-dot-updates` around installing the reviewed bridge, tool file and `com.octo.openclaw.dot-updates.plist` in the user's LaunchAgents. Initially install with **no real sources**. On failure unload that job, restore the previous bridge and tool file together and verify recovery. Preserve both databases.

`dist/context-job.js` skips processing unless macOS reports at least five minutes of input inactivity. It creates the private directory `~/.openclaw/state/dot-updates/` (0700), `feed.sqlite` and an empty `policy.json` containing `{"allow":[]}` (0600). The reader creates nothing. Place a file named `paused` there to stop ingestion while keeping expiry and revocation active. Remove it to resume. The log `~/Library/Logs/openclaw-dot-updates.log` records counts, elapsed time, process CPU and model cost. Templates use no model or network.

Only an operator with fresh owner approval for **one source at a time** may add its specific pairs. Review the producer and the exact subset of codes first. Each element of `allow` has a `pair` and a new random `approval` UUID for that grant. No wildcard exists. Available pairs are `memories.preference`, `memories.plan`, `memories.decision`, `open_tasks.open_task`, `travel.event`, `deliveries.event`, `appointments.event` and `home_devices.event`. The last only says “Home device changed.” Exclude security devices and all third-party data. This build accepts curated local snapshots only. No live producer is connected.

Publish a complete `<pair>.json` per enabled pair using an owner-only temporary file and atomic rename, as for policy edits. A synthetic example for `open_tasks.open_task.json` follows.

```json
{
  "pair": "open_tasks.open_task",
  "approval": "8199ae88-99fc-497b-8123-399260f352be",
  "records": [{
    "owner": "jeff", "origin": "octo", "key": "3efa6487-5953-4480-ac4e-7a261cf3a181",
    "code": "follow_up", "observed": "2026-12-22", "deadline": "2026-12-28"
  }]
}
```

The first two fields must match the grant. Keep a stable UUID per topic and use Pacific dates, with optional `deadline` and first inactive day `expires`. Limit each snapshot to 256 records and 128 KiB. Never reclassify Dot data as Octo data. The job rejects a whole invalid snapshot, preserving previous entries until expiry or withdrawal. Remove records from a valid snapshot to retire them. An observation date change alone is ignored.

To revoke, remove the pair (all its pairs for a source) from a valid policy. Use `{"allow":[]}` to withdraw everything. After initialization a missing, unreadable, unsafe or malformed policy stops both reads and maintenance. Repair it and retry with the same cursor. Reads suppress revoked upserts immediately. The next idle job redacts old payloads and records retirements, even during pause. Verify withdrawals before reapproval and use new approval UUIDs and fresh snapshots.

Only a continuation cursor that acknowledges an upsert can retrieve its delete. The cursor contains an opaque position and a random receipt per active record, authenticated with a per-feed key. Corrections share a receipt. Reactivation after withdrawal starts a new one. A fresh poll sees no historical deletes. Reads leave the database unchanged. Keep the cursor with its matching cache. Its length grows by about 21 characters per active receipt, up to 43,755 characters at 2,048 records. The job retains cursor history and revision markers indefinitely. A stale cursor fails explicitly. See polling for recovery.

### Reminders and house control

Bridge 0.3.3 persists pending reminders in the private paired-device directory
and resumes them after restart. It delivers through the existing Gateway device
with its current scopes. An unconfirmed delivery is logged and the private
`.sending` record is retained for inspection. The bridge skips automatic replay
of an unconfirmed send to avoid duplicate reminders.

The structured form accepts `switch.christmas_tree_switch` with `turn_on` or
`turn_off`. It submits one service call and checks the exact switch state within
about 2.5 seconds of connecting to the Gateway. A verified result reports the
state Home Assistant observed. If the write times out after submission, the
bridge reports that the state is unconfirmed and leaves the original call alone.
Refresh the ChatGPT connector's tool list if it still shows the old schema after
the bridge restarts.

Completed tool handlers log an audit record with the OAuth client, origin, tool name, outcome, and a bridge-generated correlation ID. The record contains only those fields. Connection Watch uses successful outcomes as alert context.

Tool grant changes can be reloaded on bridge 0.3.2 and later. See the
Octo MCP page for reload instructions. Tool definition changes
require a restart and may also require a change to the `external` agent's tool list.

## Funnel routes

ChatGPT doesn't connect to non-443 ports, so these paths on the shared 443 hostname go through separate Unix listeners under `~/.openclaw/mcp-proxy`. Tailscale strips each mount prefix, so each listener restores only its own prefix. The LaunchAgent configures the socket directory, which the bridge creates with owner-only permissions and rejects macOS ACLs on that directory. The local TCP listener on port 18793 serves local requests and never attributes forwarded addresses.

| Path | Purpose |
|---|---|
| `/mcp` | MCP endpoint |
| `/.well-known/oauth-protected-resource` (and `…/mcp`) | Protected resource metadata |
| `/.well-known/oauth-authorization-server` | AuthKit metadata, proxied |

A complete Funnel restore requires all three bridge sockets to be ready before the routes are recreated. See [Changing Funnel](https://octo.steinbok.net/external-integrations.html#changing-funnel).

## Environment Variables

The LaunchAgent sets `MCP_BRIDGE_TOOLS`; the service reads the rest from a private env file, `~/.openclaw/secrets/mcp-bridge/mcp-bridge.env`:

| Variable | Required | Description |
|---|---|---|
| `MCP_BRIDGE_TOOLS` | yes | Path to your tool definitions file |
| `MCP_BRIDGE_RESOURCE` | yes | Public MCP URL (`https://<funnel-host>/mcp`); must equal the WorkOS resource indicator |
| `MCP_BRIDGE_ISSUER` | yes | AuthKit domain, exactly as in tokens' `iss` |
| `MCP_BRIDGE_ALLOWED_SUBJECTS` | no | WorkOS user IDs allowed in; empty means nobody gets in |

Defaults cover the rest (device directory `~/.openclaw/secrets/mcp-bridge`, Gateway WebSocket on IPv4 loopback, port 18789, port 18793); the [mcp-bridge README](https://github.com/JeffSteinbok/openclaw-hub/tree/main/services/mcp-bridge) lists every setting. The device directory (mode 700/600, never in a repo) holds the device identity and token and `destinations.json`, the message destinations' handles and channel IDs.

## Install

The [public MCP Bridge setup guide](https://github.com/JeffSteinbok/openclaw-hub/tree/main/services/mcp-bridge) includes build instructions, example tool definitions and Gateway pairing. Octo runs the bridge as a macOS LaunchAgent. Reminder tools require bridge 0.3.3 or later.

## Logs

```bash
tail -f ~/Library/Logs/openclaw-mcp-bridge.log
```

At startup the log lists the tools and destination names it loaded. Request lines include the path and the verified OAuth `client_id`, with `client=-` when the ID is unavailable.
Successful OAuth authentication on the private Unix listeners records a validated Tailscale-forwarded client IP and labels it Funnel or tailnet. TCP calls and calls without validated forwarding metadata have an unknown origin. The socket boundary trusts the bridge account and the privileged local Tailscale daemon. The log omits <redacted-bearer-token>,
Tailscale user identities, and raw user-agent strings. Signed-in calls and authentication or tool rejections use a bounded user-agent family for watcher summaries. Keep these logs private. Refusals log the reason.
Find user IDs for the allowlist in the WorkOS dashboard. Each `send_message` logs only the destination name.
