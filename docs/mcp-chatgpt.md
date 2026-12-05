---
layout: default
title: ChatGPT Connector
description: Connect ChatGPT through AuthKit and the MCP bridge, check client tool
  grants, and recover access.
parent: 'Octo MCP: Octo for other agents'
grand_parent: External Integrations
nav_order: 2
---

# ChatGPT connector

How to add the [Octo MCP](mcp) to ChatGPT as a custom MCP server, so OctoDot (or any ChatGPT chat) can use Octo's
tools. You need the WorkOS side set up first; see [WorkOS setup](mcp-workos).

See [Robots](harness/robots) for Octo·Dot’s role and the shared approval rules.

## ChatGPT into OpenClaw

ChatGPT connects as Octo·Dot. The Owner signs in to WorkOS AuthKit, and ChatGPT presents the access token over HTTPS MCP through Tailscale Funnel. The bridge checks the Owner’s account and applies grants for the verified OAuth client registration. The bridge uses its own paired device identity to reach the Gateway under the `external` tool policy.

```mermaid
flowchart TB
    subgraph Cloud["Cloud services"]
        Auth["WorkOS AuthKit"]
        Chat["ChatGPT · Octo·Dot"]
        Auth -->|"OAuth · Owner sign-in"| Chat
    end
    subgraph Mac["Mac mini · macOS user"]
        MCP["MCP bridge · LaunchAgent"]
        Gateway["OpenClaw Gateway"]
        MCP <-->|"WebSocket · paired device"| Gateway
    end
    Chat -->|"HTTPS MCP via Funnel<br/>OAuth client and user token"| MCP
```

## Home Assistant into OpenClaw

Home Assistant runs on a separate host. It sends notifications over the home network to the Mac’s webhook proxy. The proxy validates Home Assistant’s bearer credential and forwards the request with the Gateway’s hooks credential to the `hass-hooks` agent.

```mermaid
flowchart TB
    subgraph Home["Home Assistant host"]
        HA["Home Assistant"]
    end
    subgraph Mac["Mac mini · macOS user"]
        Proxy["Webhook proxy · LaunchAgent"]
        Gateway["OpenClaw Gateway"]
        Proxy -->|"HTTP · hooks credential"| Gateway
    end
    HA -->|"LAN HTTP · sender token"| Proxy
```

## OpenClaw and Home Assistant out to model services

OpenClaw calls Anthropic and OpenAI using its configured provider credentials. Agents that inherit the defaults start with Anthropic. The Hassonic and `external` agents start with GPT‑5.6 Luna through OpenClaw’s OpenAI provider. GPT‑6 Astra is configured as a fallback. Managed web search runs through the Codex plugin in a short-lived local Codex app-server turn. Home Assistant’s LLM Vision integration makes HTTPS requests to OpenAI with its own integration key for camera analysis.

```mermaid
---
config:
  flowchart:
    nodeSpacing: 24
---
flowchart TB
    subgraph Mac["Mac mini"]
        Gateway["OpenClaw Gateway"]
    end
    subgraph Cloud["Model services"]
        Anthropic["Anthropic API"]
        OpenAI["OpenAI"]
    end
    Gateway -->|"HTTPS<br/>Anthropic provider"| Anthropic
    Gateway -->|"HTTPS<br/>OpenAI provider"| OpenAI
```

## Adding the server

1. ChatGPT → Plugins → **+** → **Add custom MCP server**.
2. URL: `https://<funnel-host>/mcp`.
3. Authentication: **OAuth**. Leave client ID and secret blank; ChatGPT registers itself with **CIMD** (preferred) or
   **DCR**.
4. Sign in on the WorkOS page with the invited account.
5. In a chat with OctoDot, select Octo and ask "what's the house status?" to try the read-only `house_status` tool.

## Routing and tool grants

WorkOS AuthKit issues the OAuth access token. The bridge verifies its signature, issuer, MCP audience, expiry and account subject. The verified client ID determines the tool allowlist. The registered ChatGPT client can use `ping`, `house_status`, `calendar`, `control_house`, `send_message` and `set_reminder`. Signed-in clients with missing or unlisted IDs can only use `ping`.

The bridge owns the Gateway pairing. The historical **Connect Octo** skill described a separate, direct pairing. The connector uses the MCP bridge and routes Gateway tool access through the `external` policy.

## Confirmations

The bridge marks `control_house`, `send_message` and `set_reminder` as write tools. ChatGPT may ask you to confirm
those calls depending on its settings. The bridge enforces the tool grants for each client, and Hass Guard enforces
the policy for home actions. The bridge marks `house_status`, `calendar` and `ping` as read-only.
See [why the tools are split this way](mcp#why-this-split).

The first sign-in by a new account is refused (`403`) until its WorkOS user ID is on the bridge's allowlist; see
[WorkOS setup](mcp-workos#allowing-a-user). After adding the ID, reinstall the connector so ChatGPT retries.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| "Couldn't discover OAuth settings"; DCR and CIMD shown as **Unavailable** | ChatGPT never reached the server's metadata. We saw this with the server on Funnel port 8443: ChatGPT doesn't connect to it | Serve on port 443 (`https://<funnel-host>/mcp`). Check the bridge log for OAuth metadata requests and subsequent `POST /mcp` requests |
| Can't add the server with "No auth" | ChatGPT requires auth here | Use OAuth |
| Dot says the connector's actions "aren't available" | The connector is stuck on an earlier failed sign-in (for example a `403` before the user was allowlisted) | Reinstall the connector, then start a new chat |
| Dot only sees `ping`, or an old tool list | The verified client ID may have no grant, the bridge may lack its Gateway pairing, or ChatGPT may have cached an older list | Check the verified client ID in the bridge log against the client allowlist, confirm the bridge loaded the Gateway tools, then refresh or reinstall the connector |
| Every house or calendar question fails | The bridge can't reach the Gateway, or its device was removed | `openclaw devices list` should show the bridge's device; verify its `operator.read` and `operator.write` scopes, and arrange an owner-approved re-pair if needed (see [mcp-bridge install](services/mcp-bridge#install)) |
| Every call fails with `401` | Token audience or issuer doesn't match (resource indicator changed, or wrong AuthKit domain) | Compare the resource indicator, `MCP_BRIDGE_RESOURCE` and `MCP_BRIDGE_ISSUER` |

The bridge log on the Mac mini shows request paths and refusal reasons. Sign-in records include a bounded
user-agent family such as `openai-mcp` in the `watch` field.

```bash
tail -f ~/Library/Logs/openclaw-mcp-bridge.log
```
