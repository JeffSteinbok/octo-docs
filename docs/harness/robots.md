---
layout: default
title: Robots
description: "How Octo\u2019s three bodies connect, recover access, and verify owner\
  \ approvals."
parent: Engineering Harness
nav_order: 4
---

# Robots

Octo is one assistant persona with one owner and three bodies. Each body runs in a different environment.

| Body | Runtime and role |
|---|---|
| **Octo·Claw** | OpenClaw runs the day-to-day assistant. Its agents, plugins and configuration live under `agents/`, `plugins/` and `config/`. |
| **Octo·Orca** | Orca-Octo is an [Orca](https://github.com/stablyai/orca) bot that handles engineering for Octo. Its setup is backed up in this repo under `robots/orca/`. |
| **Octo·Dot** | ChatGPT connects to Claw through the OAuth-protected MCP bridge. See the [ChatGPT Connector](../mcp-chatgpt). |

Steward is a separate persona that maintains open-source repositories.

## Orca-Octo

Orca-Octo takes Octo issues from triage through deployment. It dispatches implementation workers, arranges independent reviews, makes configuration changes in health-checked steps, and maintains the docs. The owner approves changes and authorizes any administrative action. The Octo·Orca GitHub App identity is used for engineering writes. Setup instructions are in `scripts/github-app/README.md`.

The backlog sweep picks up `orca:approved` only when the approval came from Jeff. Octo·Orca claims work with `orca:in-progress`, uses `orca:needs-human` for issues that need a decision, and honors `orca:skip`. Larger changes get a written plan on the Orca item for Jeff’s approval before implementation. A worker commits locally, an independent reviewer checks the commit, and local checks must pass before pushing. Live changes require separate approval and health checks. Milestones go to one Discord #coding thread per issue through the Octo·Orca bridge. See the [retired Issue Lifecycle](issue-lifecycle) for the migration and rollback.

## Octo·Dot

ChatGPT connects to the bridge’s `/mcp` endpoint and signs in through WorkOS AuthKit. AuthKit issues an access token. The bridge checks its signature, issuer, MCP audience, expiry and allowlisted user subject, then selects the tool grants for the verified OAuth client registration. A signed-in client with a missing or unlisted client ID receives only `ping`.

The bridge owns the paired Gateway device, with `operator.read` and `operator.write` scopes. House status and calendar reads call Gateway tools under the `external` agent policy without an agent turn. House control runs in `agent:external:mcp` under Hass Guard. The bridge delivers messages to configured destinations and schedules one-time reminders for the owner. These routes have no access to `main`.

The old **Connect Octo** skill is historical. It described a separate direct ChatGPT-to-Gateway pairing whose live setup was recorded as pending. For recovery, check the OAuth registration and tool grants if Dot sees only `ping`. Check the bridge’s Gateway pairing if house or calendar calls fail. The [ChatGPT Connector](../mcp-chatgpt) has the full recovery steps.

## Guarded handoff

The guarded handoff between Orca and OpenClaw is live.

- **Orca to Claw.** The relay workspace answers read-only handoffs in `agent:relay:auto-octo`. Follow the relay rollout checks before switching the sender. The guarded main route stays available for rollback.
- **Claw to Orca.** The `orca-send` channel carries status updates and questions only.

## Trust model

Only the owner can approve, through an owner-authenticated channel or a GitHub approval label verified as applied by the owner. Messages from Octo and other robots are requests, never approvals. Display names, sender labels and shared accounts provide context. Approval requires verified owner attribution. The owner typing directly in ChatGPT supplies intent for the existing MCP tools. The bridge marks house control, message sends and reminders as write tools. ChatGPT may ask for confirmation depending on its settings. The bridge enforces per-client tool grants, and Hass Guard enforces the policy for home actions. An OAuth token and client ID identify the signed-in account and client. They cannot establish who wrote a specific request. Pushes, deployments, restarts and other privileged actions require separate owner approval under the same rules. A local process has the authority of its configured access on that machine. See the [Security Model](../security-model) for the enforced boundaries.

## Adding a robot

1. Choose its persona, body name and repo home.
2. Assign a dedicated GitHub identity, record stable routing addresses in private configuration, and define the robot's permitted actions and approval boundaries.
3. Back up its setup, define a health check, and add it to the docs.
