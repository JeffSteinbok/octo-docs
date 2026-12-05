---
layout: default
title: Connection Watcher
description: Monitor Gateway pairings and live connections with IP attribution and
  trusted CIDRs.
parent: Engineering Harness
nav_order: 4
---

# Connection watcher

The root hourly `connection-watch` command checks Gateway pairings and connections, MCP bridge access, webhook proxy authentication, Funnel routes, and tailnet membership. A healthy run emits no text. The command sends one summary per run to Discord #octo-status. It falls back to the owner’s iMessage route if the Gateway does not confirm Discord delivery. Cron delivery is disabled because the command needs the Gateway receipt to confirm each send. Logs without verified MCP client attribution do not produce client or IP findings. The MCP bridge logs tool refusals and records validated Tailscale origin IPs for signed-in calls. An unfamiliar signed-in IP can alert even when the OAuth client ID is unavailable.

The watcher checks for more than 20 MCP 401 responses or webhook auth rejections in any rolling hour. It reads new log data from a saved byte offset and follows renamed or copy-truncated logs through retained numbered archives, including gzip archives. If the checkpoint tail or an intervening generation is missing or unreadable, it reports the gap and processes the readable history. A content fingerprint identifies a retained archive after gzip compression. The watcher keeps the last known identity and fingerprint when an archive stat fails and backfills missing fingerprints from readable archives. Each detected gap gets its own checkpointed sequence number, so retries deduplicate and a later gap can alert. Archive identities and modification metadata distinguish shifted archives from overwritten archives. The first upgraded scan uses the prior checkpoint time to identify newer archives and reports uncertainty if a zero-offset legacy checkpoint cannot distinguish an old archive from an overwritten one. The legacy cutoff stays fixed for each log until its cursor upgrades, including when a read fails or an operator edits the baseline. Device inventory and route changes are checked each run. Related findings from the same scan, verified Funnel source, OAuth client, and hour appear together in the summary. Each finding takes one line. Findings with incomplete attribution appear separately. Unknown-client alerts say when the IP is unavailable. Short fingerprints identify findings without including raw log text, device IDs, OAuth client IDs, or tokens. Confirmed findings are suppressed for the lifetime of the checkpoint, including each burst category. Unconfirmed batches stay pending and retry on the next run with stable Gateway idempotency keys for each route. If an acknowledgement is lost and the Gateway’s dedupe window expires, a retry can deliver a duplicate.

The remote-access smoke script registers each intentional webhook and MCP rejection with a fresh one-time marker in `~/.openclaw/state/connection-watch-smoke/`. Each registration is bound to the service, exact route, and direct loopback. The service adds those details to the rejection log only for a marked request received directly on loopback. The watcher requires a matching recent registration and accepts it once. Public probes check routing, discovery, and signed webhook behavior. Ordinary rejections, forwarded markers, and replays count toward alerts. Keep the registration directory private to the OpenClaw account.

The summary can include observed successful tools for the matching OAuth client and origin, or a ping-only note based on the configured `clientTools` file. Verified Funnel origin addresses provide home-network context. A signed-in request using the configured OctoDot OAuth client and the `openai-mcp` user-agent family can change IPs without triggering a client or IP alert. The watcher still checks unfamiliar client IDs, tool refusals, auth bursts, and OctoDot requests from an unfamiliar IP with another user-agent family. If the configured grant cannot be verified, the usual client and IP checks apply.

Gateway device and node inventory alerts track new and pending pairings. Changes to a paired device’s last-seen IP do not generate an inventory alert. On its first run against a legacy checkpoint, the watcher clears non-loopback Gateway IP approvals because the old baseline mixed inventory and live addresses. The watcher checks unfamiliar IPs on live Gateway connections independently and trusts connections authenticated with a Gateway-verified device token. Gateway alerts show the live or inventory source, IP, device name, client, and role when available. Public IPs can include a short WHOIS organization, reverse DNS, or network label. Lookups share a two-second alert budget, cache successful results for a day and misses for an hour, and send the public IP to the configured DNS resolver and WHOIS servers.

Put trusted home, VPN, or work CIDRs in the private `~/.openclaw/state/connection-watch/allowed-cidrs.json` file alongside `home-prefixes.json`. Use a JSON array such as `["192.0.2.0/24", "2001:db8:55::/64"]`. Matching IPv4 and IPv6 addresses suppress unfamiliar Gateway and signed-in MCP connection findings. Pairing, tool refusal, and authentication burst checks continue to run. An absent file supplies an empty list. An unreadable or invalid file is reported and monitoring continues with an empty list.

Configure household networks in the private `~/.openclaw/state/connection-watch/home-prefixes.json` file. Use a JSON array of CIDR strings, for example `["2001:db8:55::/64"]`. For known OAuth clients other than OctoDot with a verified signed-in Funnel origin, a configured IPv6 /64 or exact IPv4 /32 counts as a familiar source for the IP check. A missing or invalid file leaves home-network attribution unavailable.

Alerts give the count, Pacific time, and up to three caller locations and user-agent families. They include overlapping health checks or deploys and troubleshooting steps where relevant. A burst counts the busiest rolling hour observed in that scan. The bridge and webhook proxy provide origin categories and validated addresses where available. Alerts use a short allowlisted user-agent family, from the fixed set `curl`, `browser`, `node`, `openai-mcp`, and `other`. Older log records can have unknown origins or user agents. The watcher reads local health-check run markers and reports, and can only attribute a lock to steps recorded while it was held. A local burst during a deployment can be test traffic, but the alert preserves mixed and public origins for investigation.

## Initialize and update

Run the commands as the OpenClaw user. Set `WATCHER` to the installed script or the path in your checkout.

```sh
python3 "$WATCHER" --initialize --bridge-client-log
python3 "$WATCHER" --dry-run --bridge-client-log
python3 "$WATCHER" --accept KIND VALUE
```

Use `--bridge-client-log` only when the running bridge appends its verified `client=` field (0.3.1 or later), and use the same setting in the hourly cron. A legacy user-agent can mimic that field, so omit the flag on older builds. Initialization snapshots live inventory and offsets, and seeds Gateway client identities and addresses observed in the preceding hour of available log history. It requires review of pending pairings before creating a baseline. The private file at `~/.openclaw/state/connection-watch/watch.json` contains the baseline, log offsets, recent rejection timestamps, pending alert batches, and confirmed anomaly fingerprints. Keep it private. Checkpoint saves sync the new file and its parent directory.

After verifying a change, use the exact value from its source. The accepted kinds are listed by `--help` or an invalid `--accept` invocation. Pairing kinds use the device or node ID (or request ID if absent), `gateway-client` uses `client:mode`, IP kinds use the canonical address, and `tailnet-device` uses the Tailscale stable peer ID. Funnel values use the route prefix and compact key-sorted JSON from Funnel status, for example `'TCP 443 {"HTTPS":true}'`. Accepting a changed route replaces the old value for the same key. Use `--remove-funnel-route VALUE` for an approved route removal.

For a synthetic alert, run `--dry-run --fixture FILE` with JSON containing `source` (`gateway`, `bridge`, or `webhook`) and a single `line` using the corresponding log format. The command prints the alert and leaves the checkpoint untouched.


## Scheduled checks

The watcher runs as the OpenClaw user once an hour. It confirms alert delivery itself, so scheduler delivery stays disabled. Before changing an existing job, test with a synthetic fixture in dry-run mode, compare the job settings and verify the rollout with the [Health Check](healthcheck). Keep recipient addresses in the instance’s private configuration.
