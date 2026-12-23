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

Reads call OpenClaw tools directly under the deliberately limited `external` agent and come back condensed; house changes go to that agent and through Hass Guard; messages go straight out through the Gateway to named destinations.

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

### Private Dot extension

The ChatGPT setup guide describes daily use. Only the registered Dot client has context grants. Neither handler asks an agent, invokes a Gateway tool or changes Octo memory. The bridge searches the main agent's MEMORY.md and Markdown memory notes locally for matching topics in facts and preferences. It compares normalized values, so paraphrases can be missed and older notes can raise false alarms. Content filters are heuristic. Send only non-sensitive, single-topic summaries.

SQLite transactions in the private `~/.openclaw/dot-context` directory preserve revision history for the latest update of each ID, including tombstones. A disputed correction keeps the prior accepted version alongside the conflict. Expired text disappears from queries immediately and is cleared on the next sync. Reuse stable IDs because the store permits 2,048 distinct IDs including tombstones. Main can use `dot-context-search tea` or a local job can import `searchContext(query)` from `dist/context-search.js`. Results are labelled untrusted data and never authorize actions.

The generic bridge lives in openclaw-hub. Run `services/mcp-bridge/build.sh <new-staging-directory>` from Octo with Node 24 and a warm npm cache. The script exports a pinned bridge revision from a local clone (override with `HUB_REPO`), applies the private registration patch and runs the TypeScript build and complete bridge tests offline. When updating the pin, review the patch against upstream and rerun the suite.

The private LaunchAgent build uses `dist`, `package.json` and `node_modules` from the staged `services/mcp-bridge` directory under `~/.openclaw/mcp-bridge-app`. The generic build alone cannot load these tool definitions. Keep the previous build, plist and tool file together for rollback. Treat installation, restart and grants as one approval-gated rollout. Check the bridge with step `mcp-dot-context` and the main-only search command with `main-dot-context-search`. Restore the prior files and grants on failure and verify recovery. Preserve the separate SQLite store.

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
