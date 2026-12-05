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

## How OpenClaw and OpenAI communicate

OpenClaw’s Hassonic and external agents use GPT‑5.6 Luna through the OpenAI
provider. GPT‑6 Astra is configured as a fallback for both agents and for
agents that inherit the defaults, which start with Anthropic models. The
OpenAI provider uses OpenClaw’s own runtime for these routes. Managed web
search uses Codex Hosted Search. The Codex plugin runs each search in a
short-lived Codex app-server turn, regardless of the calling agent’s model.

ChatGPT connects as Octo·Dot. WorkOS AuthKit handles OAuth sign-in. The MCP
bridge verifies the OAuth token and applies the registered client’s tool
grants before routing a request to OpenClaw. The configured Home Assistant
LLM Vision integration also calls OpenAI directly for camera analysis.

```mermaid
flowchart TB
    subgraph Outbound["OpenClaw to OpenAI and Codex"]
        Agents["OpenClaw agents"] <-->|"Primary or fallback inference"| Provider["OpenAI provider<br/>OpenClaw runtime"]
        Provider <--> Models["OpenAI models"]
        Agents <-->|"Managed web search"| AppServer["Codex app-server"]
        AppServer <--> Search["Codex Hosted Search"]
        Vision["Home Assistant LLM Vision"] <-->|"Frames and summaries"| Models
    end

    subgraph Inbound["ChatGPT to OpenClaw"]
        Dot["ChatGPT · Octo·Dot"] <-->|"OAuth sign-in"| AuthKit["WorkOS AuthKit"]
        Dot <-->|"MCP calls and results"| Bridge["MCP bridge<br/>Verify OAuth token and apply client tool grants"]
        Bridge <-->|"Permitted tools under external policy"| Gateway["OpenClaw Gateway"]
    end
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
