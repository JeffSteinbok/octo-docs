---
layout: default
title: Robots
description: "How Octo\u2019s three bodies connect, recover access, and verify owner\
  \ approvals."
parent: Engineering Harness
nav_order: 1
---

# Robots

Octo is one assistant persona with one owner and three bodies. Each body runs in a different environment.

| Body | Runtime and role |
|---|---|
| **Octo·Claw** | OpenClaw runs the day-to-day assistant. See [Agents & Channels](../agents-channels) for how Octo’s assistants are set up. |
| **Octo·Orca** | Orca-Octo is an [Orca](https://github.com/stablyai/orca) bot that handles engineering for Octo. Its setup is backed up in this repo under `robots/orca/`. |
| **Octo·Dot** | ChatGPT connects to Claw through the OAuth-protected MCP bridge. See the [ChatGPT Connector](../mcp-chatgpt). |

Steward is a separate persona that maintains open-source repositories.

## Orca-Octo

Orca-Octo takes Octo issues from triage through deployment. It dispatches implementation workers, arranges independent reviews, makes configuration changes in health-checked steps, and maintains the docs. The owner approves changes and authorizes any administrative action. The Octo·Orca GitHub App identity is used for engineering writes. See [GitHub’s guide to installation access tokens](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app).

The backlog sweep picks up `orca:approved` only when the approval came from the owner. Octo·Orca claims work with `orca:in-progress`, uses `orca:needs-human` for issues that need a decision, and honors `orca:skip`. Larger changes get a written plan on the Orca item for the owner’s approval before implementation. A worker commits locally, an independent reviewer checks the commit, and local checks must pass before pushing. Live changes require separate approval and health checks. Milestones go to one Discord #coding thread per issue through the Octo·Orca bridge. Orca-Octo replaced the old issue lifecycle workflow.

## Octo·Dot

ChatGPT connects to the bridge’s `/mcp` endpoint and signs in through WorkOS AuthKit. AuthKit issues an access token. The bridge checks its signature, issuer, MCP audience, expiry and allowlisted user subject, then selects the tool grants for the verified OAuth client registration. A signed-in client with a missing or unlisted client ID receives only `ping`.

The bridge owns the paired Gateway device, with `operator.read` and `operator.write` scopes. House status and calendar reads call Gateway tools under the `external` agent policy without an agent turn. House control runs in `agent:external:mcp` under Hass Guard. The bridge delivers messages to configured destinations and schedules one-time reminders for the owner. These routes have no access to `main`.

The old **Connect Octo** skill is historical. It described a separate direct ChatGPT-to-Gateway pairing whose live setup was recorded as pending. For recovery, check the OAuth registration and tool grants if Dot sees only `ping`. Check the bridge’s Gateway pairing if house or calendar calls fail. The [ChatGPT Connector](../mcp-chatgpt) has the full recovery steps.

## Guarded handoff

Orca-Octo sends read-only requests with `openclaw agent --agent relay` and a
`Handoff:` first line. The `handoff-guard` plugin enforces the relay session’s
tool allowlist. OpenClaw sends status and questions through the `orca_send`
tool, which the `orca-send` plugin delivers to an allowlisted Orca bot. Orca-Octo
answers a question with one `Answer:` turn in the relay, using the original
subject. The guarded main-agent route is reserved for rollback.

```mermaid
flowchart TB
    Orca["Orca-Octo"]
    Relay["OpenClaw relay<br/>handoff-guard tool allowlist"]
    Main["OpenClaw main"]
    Bridge["orca-discord-bridge<br/>Separate Discord bot"]
    Coding["Discord #coding<br/>Threads and approval cards"]
    Owner["Owner"]

    Orca <-->|"Handoff: or Answer: via relay CLI"| Relay
    Orca -.->|"Guarded main route, rollback only"| Main
    Main -->|"orca_send status or question"| Orca
    Main --- ClawDiscord["OpenClaw's Discord bot"]
    Orca <-->|"Milestones, cards and signed receipts"| Bridge
    Bridge <--> Coding
    Owner -->|"Decides on the Orca item"| Orca
    Orca <-->|"Triage and push as GitHub App"| GitHub["GitHub issues and repository"]
```

### Question and deploy approval

A bot’s question or answer is a request. For deployment, the owner answers on
the Orca item or chooses Approve on its Discord card. Orca verifies the signed
receipt against the current pending ask before counting the card choice as
an approval.

```mermaid
sequenceDiagram
    participant Main as OpenClaw main
    participant Orca as Orca-Octo
    participant Relay as OpenClaw relay
    participant Discord as Discord bridge
    actor Owner
    Main->>Orca: orca_send question
    Orca->>Relay: Answer: with original subject
    Note over Orca,Relay: Bot messages carry requests
    Orca->>Orca: Worker commits, independent review and local checks pass
    Orca->>Orca: Push reviewed commit as GitHub App
    Orca->>Discord: Post deploy approval card for current Orca item
    Discord->>Owner: Show the card in Discord
    Owner->>Discord: Choose Approve
    Discord-->>Orca: Deliver signed decision receipt
    Orca->>Orca: Verify owner choice and current pending ask
    Orca->>Main: Run baseline health check, then hot reload
    Orca->>Main: Wait for readiness and verify health
```

## Trust model

Only the owner can approve, through an owner-authenticated channel or a GitHub approval label verified as applied by the owner. Messages from Octo and other robots are requests, never approvals. Display names, sender labels and shared accounts provide context. Approval requires verified owner attribution. The owner typing directly in ChatGPT supplies intent for the existing MCP tools. The bridge marks house control, message sends and reminders as write tools. ChatGPT may ask for confirmation depending on its settings. The bridge enforces per-client tool grants, and Hass Guard enforces the policy for home actions. An OAuth token and client ID identify the signed-in account and client. They cannot establish who wrote a specific request. Pushes, deployments, restarts and other privileged actions require separate owner approval under the same rules. A local process has the authority of its configured access on that machine. See the [Security Model](../security-model) for the enforced boundaries.

## Adding a robot

1. Choose its persona, body name and repo home.
2. Assign a dedicated GitHub identity, record stable routing addresses in private configuration, and define the robot's permitted actions and approval boundaries.
3. Back up its setup, define a health check, and add it to the docs.

Next, see [Octo MCP](../mcp) for the bridge that connects outside assistants to Octo.
