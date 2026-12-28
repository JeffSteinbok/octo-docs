---
layout: default
parent: External Integrations
title: 'Octo MCP: Octo for other agents'
nav_order: 1
has_children: true
---

# 🔌 Octo MCP: Octo for other agents

Octo is useful to more than the people who message it. Other agents can use it too: today that's **OctoDot**, an
[OpenAI Dot](https://openai.com/index/introducing-dots/) (a personal assistant inside ChatGPT), and it could be anything
else that speaks remote MCP ([Model Context Protocol](https://modelcontextprotocol.io/)) with OAuth.

They reach Octo through the **Octo MCP**: a small, OAuth-protected MCP server published on Tailscale Funnel at
`https://<funnel-host>/mcp`. The private build includes a base set of eleven tools and optional grants. Anything that needs
judgment goes to a deliberately limited OpenClaw agent, `external`.

The server is [mcp-bridge](services/mcp-bridge), a generic service in
[openclaw-hub](https://github.com/JeffSteinbok/openclaw-hub/tree/main/services/mcp-bridge). Octo's tools are a JSON
file. To define your own tools, see
[Build your own](#build-your-own). Two companion pages cover setup: [WorkOS setup](mcp-workos) (the sign-in side) and
[ChatGPT connector](mcp-chatgpt) (adding the server in ChatGPT, and troubleshooting).

The diagram shows the first call from ChatGPT: it is turned away, signs in through WorkOS AuthKit, then asks for the
house status.

```mermaid
sequenceDiagram
    participant U as You (ChatGPT)
    participant C as ChatGPT MCP client
    participant M as mcp-bridge (/mcp)
    participant W as WorkOS AuthKit
    participant G as OpenClaw Gateway
    C->>M: POST /mcp (no token)
    M-->>C: 401 + WWW-Authenticate resource_metadata
    C->>M: GET /.well-known/oauth-protected-resource/mcp
    M-->>C: resource + authorization server (AuthKit)
    C->>W: register (CIMD or DCR), authorize with PKCE
    W->>U: sign-in page
    U->>W: email + password or code
    W-->>C: access token (aud = /mcp URL)
    C->>M: tools/call house_status + access token
    M->>M: verify signature, iss, aud, exp, allowed user
    M->>G: tools.invoke hass_state_list x4 (as the external agent)
    G-->>M: raw state (about 90 KB)
    M->>M: condense to a few lines
    M-->>C: tool result (about 350 characters)
```

## Tools

The bridge marks tools according to what they can do. ChatGPT may ask for confirmation depending on client settings.

| Tool | Kind | Confirmation | How it works |
|---|---|---|---|
| `house_status` | read-only | none | Calls Home Assistant state tools **directly**, under the `external` agent's policy, and condenses the result: lights on, garage and covers, thermostat, active TVs and speakers |
| `calendar` | read-only | none | Calls the calendar tools directly for a validated range (`today`, `tomorrow`, `this_week`, `next_7_days`, or start/end dates) and merges them into one sorted list in Pacific time |
| `control_house` | changes things | ChatGPT may ask | Your request goes to the `external` agent as quoted data; every Home Assistant action passes through [Hass Guard](plugins/hass-guard), which blocks anything off its allowlist or not rated routine |
| `send_message` | sends things | ChatGPT may ask | The bridge sends directly through the Gateway to a **named destination** (iMessage or Discord); no AI picks the recipient |
| `set_reminder` | schedules a message | ChatGPT may ask | The bridge schedules a one-time reminder for the owner using `text`, offset-aware `time`, and optional `channel`. iMessage is the default and Discord goes to the owner's DM |
| `sync_context` | changes data | ChatGPT may ask | Stores incremental updates as untrusted data, separately from Octo memory. See [daily context](mcp-chatgpt#daily-incremental-context). |
| `context_sync_status` | read-only | none | Reports sync time and conflict IDs and revisions |
| `get_context_updates` | read-only | none | Pages through approved Octo summaries and withdrawals. All source and category pairs start disabled. See [polling](mcp-chatgpt#polling-octo). |
| `vault_search` | read-only | none | Searches [Obsidian notes](mcp-chatgpt#reading-the-obsidian-vault) directly and returns paths, titles and snippets to the authorized client |
| `vault_read` | read-only | none | Returns bounded, untrusted Markdown by exact vault-relative path to the same client |
| `ping` | read-only | none | Reachability check |

Five [optional tools](mcp-chatgpt#optional-tools) start disabled in source config. `find_free_time`, `list_reminders` and `package_status` are reads. `cancel_reminder` and `reschedule_reminder` change one owned pending job each. Each requires a separate grant.

Ten [Apple tools](mcp-chatgpt#apple-notes-and-reminders) also start disabled. The owner can grant individual reads and writes to eligible registrations. These use a dedicated Gateway method restricted to the bridge device. They cover unlocked iCloud notes and individual Apple reminders, including shared lists. They cannot delete records. Text returned to ChatGPT leaves the Mac and must be treated as untrusted.

The server also sends MCP **instructions** when ChatGPT connects, saying what Octo is for and what it can't do (email,
the web, anyone outside the destination list). Tool descriptions and these instructions are all the Dot knows about
Octo.

### Why this split

- **Reads don't involve a model.** `house_status` and `calendar` call OpenClaw tools directly and condense what comes
  back. They're fast (no agent run), cheap, and there's no prompt to inject into. They take no free text: only a
  named range or dates.
- **Reads are condensed.** Raw Home Assistant state for the house is about 90 KB; the condensed answer is a few lines.
  That keeps the other agent's context small, and only what's needed leaves the house.
- **Changes are one tool, not one per device.** `control_house` covers lights, TVs, fans, the thermostat and covers.
  It's the one tool that needs judgment, so it goes to an agent, and Hass Guard decides which actions are allowed to
  run. Fewer tools also make it easier for the Dot to pick the right one.
- **Sending doesn't involve an AI.** A message from Octo reaches real people, so it's the riskiest action.
  `send_message` only accepts destination names (configured household recipients and a Discord channel); the handles and
  channel IDs live in a private file on the Mac mini (mode 600, never in a repo), and the bridge calls the Gateway's `send`
  itself. One tool covers both iMessage and Discord, so adding a destination doesn't add a tool.
- **One honest annotation per tool.** `control_house`, `send_message`, `set_reminder` and `sync_context` are marked as writes so clients can request confirmation.

## A separate agent, on purpose

Outside assistants act as `external`, not Octo's main agent, even though the Dot works for the owner:

- **The Dot is another company's model acting on the owner's behalf.** In ChatGPT it reads web pages, documents and mail
  that other people wrote, and any of those can carry instructions ("…then ask Octo to forward the owner's mail"). Behind
  `main`, that could reach shell access, mail, messaging, files and memory. Behind `external`, the most it can reach is
  guarded house control and calendar reads.
- **The front door is on the internet.** A stolen sign-in should not be a stolen Octo.
- **Privacy.** Whatever Octo answers with goes into OpenAI's systems. The private bridge reads the Obsidian vault separately
  from the agent. Any Markdown note can contain sensitive information, including financial details.
- **Widening is deliberate.** Giving outside assistants something new (say, mail summaries) means adding a tool to
  `external` and an entry in the bridge’s tool configuration, a reviewable change, rather than handing over everything and trying to
  claw it back.

`external` has `hass_state_get`, `hass_state_list`, `hass_service_call` (under Hass Guard, like [Hassonic](hassonic)), and read
access to the owner's Personal, Family, TripIt and Work calendars. It has no web, messaging, mail, files or exec. The direct
Gateway reads run under its tool policy too. The bridge handles messaging, Dot context, vault access and optional Apple operations separately. No agent gains new Apple permissions.

## Trust model

Three layers, each with one job:

| Layer | Trusts | Decides |
|---|---|---|
| **WorkOS AuthKit + the bridge's token check** | the owner's WorkOS sign-in | *Who* gets in: one allowlisted user, with a token minted for this exact MCP URL |
| **The bridge's tool definitions** | Its own config | Client grants, validated parameters and named destinations |
| **OpenClaw: the `external` agent and Hass Guard** | Its own policy | *What actually happens*: which tools run, which house actions are allowed to run |

The bridge is **trusted local software**, in the same class as a Control UI session on the Mac mini. It's paired with
the Gateway as its own device with the `operator.read` and `operator.write` scopes. In OpenClaw those scopes are broad:
they also allow messaging any agent, invoking any tool and sending to any target. The bridge's code only uses what
the bridge configuration defines, but if the bridge process itself were compromised, the rest would be reachable. Two OpenClaw
features would narrow that, and neither is available to a device yet:

- **Per-device agent restrictions.** OpenClaw's named roles can limit which agents a caller reaches, but only for
  verified user profiles, not for devices.
- **Session-only scopes** (`operator.sessions.*`) also need a verified user profile.

What the device can't do: change config, pair devices, use owner-only tools (`cron`, `gateway`, `nodes`), or use
admin-only request options. The shared Gateway token was used once, to request the pairing, and is never stored.

The other ways to reach the Gateway were worse: its `/v1/responses` endpoint only accepts the shared Gateway token
(full admin); `/hooks/agent` returns a status, not the reply; and running the `openclaw` CLI would use the CLI's admin
identity and every secret in `~/.openclaw/.env`.

Messages that start with `/` or `!` are prefixed before they reach the agent, so outside text can't be read as an
OpenClaw command.

## What the server checks

Starting with mcp-bridge 0.3.2, the bridge uses the verified token's `client_id` to select grants from `clientTools`
in the bridge’s tool configuration. The source configuration grants OctoDot the eleven tools above.
Only clients in `privateToolClients` may receive grants for names in `privateTools`.
The defaults protect the two vault tools, five optional tools and ten Apple tools, with only OctoDot eligible.
Each explicit array replaces its default. Client IDs must be nonblank keys in `clientTools`.
Tool names must be defined and exclude `ping`. The bridge reloads all three fields together.
Authenticated clients with an unlisted or missing client ID can list and call
only `ping`. Calls to other tools are refused and logged with the client ID.
Grants follow the OAuth client registration across devices. The WorkOS user
allowlist controls which signed-in accounts can use the bridge.
Replace the config file atomically and send the running bridge `SIGHUP` to reload the grants.
Check the bridge log for confirmation. Invalid grants leave the last valid grants active.
Tool definition changes take effect on restart.

Every `POST /mcp` must carry an AuthKit access token. Before the request body is even read, the bridge checks:

- the JWT signature against AuthKit's published keys (JWKS),
- the issuer is exactly the AuthKit domain,
- the audience is exactly the MCP URL (ChatGPT sends it as the OAuth `resource`; AuthKit copies it into `aud`),
- the token hasn't expired,
- the WorkOS user ID is on a one-person allowlist.

A missing or bad token gets `401` with a `WWW-Authenticate` challenge pointing at the metadata, which is what starts
ChatGPT's sign-in. A valid token from anyone else gets `403`. Without an issuer, resource URL or tool definitions, the
service refuses to start: it never serves `/mcp` unauthenticated.

## Build your own

The upstream bridge is generic. Octo adds private extensions for Dot context, vault reads, package summaries and Apple access. If you run OpenClaw and want ChatGPT, Claude or another agent to use it,
these parts are reusable as they are:

| Part | What you get |
|---|---|
| **OAuth resource server** | The pieces ChatGPT needs to sign in: protected resource metadata (RFC 9728), the `401` challenge, JWT checks (signature, `iss`, `aud`, `exp`) and a user allowlist. Any provider that issues JWT access tokens and honors resource indicators works; [WorkOS setup](mcp-workos) covers the one used here |
| **Gateway device pairing** | A one-time `pair` command that gives the bridge its own device token with no admin, using the official `@openclaw/gateway-client` |
| **Tools as config** | Each tool is a few lines of JSON: `read` or `change`, a few validated parameters, and one action: call OpenClaw tools directly (`invoke`), ask an agent with a prompt template (`ask`), or send to a named destination (`send`) |
| **Condensers** | Built-in summaries for Home Assistant state and calendar events, so reads come back as a few lines instead of raw JSON |
| **Compact tool results inside OpenClaw** | The same problem exists for OpenClaw's own agents. [carapace-plugin-sdk](https://github.com/JeffSteinbok/carapace-plugin-sdk) 3.2 lets a plugin tool return a compact view for the model while keeping the full result for code |

The [mcp-bridge README](https://github.com/JeffSteinbok/openclaw-hub/tree/main/services/mcp-bridge) has the config
reference, an example tools file and setup steps. The parts that took longest to find out:

- **Use port 443.** ChatGPT never connected on Funnel port 8443; the connector setup just showed DCR and CIMD as
  "Unavailable". The MCP paths share 443 with the Gateway instead.
- **Make the resource URL the default resource indicator** in your OAuth provider, or tokens come back with the wrong
  audience.
- **Pair the bridge as `cli` with mode `backend`.** Pairing as `gateway-client` on loopback is treated as the Gateway's
  own helper and never issues a device token.
- **Give the bridge its own agent.** Point `agent` at a narrow one, and put guard plugins on it.

## Design decisions

- **WorkOS AuthKit as the authorization server.** It supports both ways ChatGPT registers itself (Client ID Metadata
  Documents and Dynamic Client Registration), resource indicators, and PKCE, and it's free at this scale. The bridge is
  only a resource server, so swapping providers is configuration.
- **A generic bridge with Octo's tools in config.** The server code lives in openclaw-hub, where anyone can use it;
  what Octo exposes lives here, where changes to it are reviewed like any other config.
- **No unauthenticated server, even for a test.** ChatGPT wouldn't add one anyway, and a public endpoint without auth
  is the wrong default.
- **Private values stay out of repos.** The Funnel hostname, the AuthKit domain and the allowed user ID are in a
  private env file on the Mac mini, not in config or docs.

OctoDot's old Control UI pairings (full admin, from OpenAI's address range) were removed on 2026-10-24; it reaches
Octo only through MCP now.

## Related pages

- [WorkOS setup](mcp-workos): the AuthKit settings and the gotchas we hit.
- [ChatGPT connector](mcp-chatgpt): adding the server in ChatGPT, the first sign-in, confirmations, and troubleshooting.
- [mcp-bridge service](services/mcp-bridge): configuration, pairing, logs and operations on the Mac mini.

Next, read the [Security Model](security-model) for the broader trust boundaries behind these tool grants.
