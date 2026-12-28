---
layout: default
title: Release Notes
nav_order: 13
---

# Release Notes

[Subscribe (Atom)](release-notes.xml)

## Week of Dec 21 – 27, 2026

- **Read Kindle highlights in OpenClaw.** Octo Satellite can list books in your Kindle Notebook and retrieve highlights and notes for a selected book. [OpenClaw tools](https://github.com/JeffSteinbok/openclaw-hub/pull/223) · [Octo Satellite](https://github.com/JeffSteinbok/octo-satellite/pull/6)
- **Find free time without sharing event details.** The MCP bridge can suggest up to three openings across calendars. Clients need explicit access, and the bridge withholds suggestions if a required calendar is stale or incomplete. [MCP bridge](https://github.com/JeffSteinbok/openclaw-hub/pull/219)
- **Download OneDrive files into an agent’s workspace.** Set `localTransfers.downloadRoot` to a relative path to confine downloads to a private folder where the agent can work with the files. [Microsoft 365 plugin](https://github.com/JeffSteinbok/carapace-m365/pull/95)

## Week of Dec 7 – 13, 2026

- **Microsoft 365 2.0 on ClawHub.** All 43 tools now use names like `m365_mail_read`, and feature names match Microsoft Graph scopes such as `Mail.Read`. The old names no longer work. Use the VS Code migration agent to preview changes to your settings, prompts, and scripts before upgrading. [Microsoft 365](https://clawhub.ai/jeffsteinbok/plugins/carapace-m365) · [Migration guide](https://github.com/JeffSteinbok/carapace-m365/blob/main/migration/1_7_to_2_0.md)
- **Obsidian Vault debuts on ClawHub.** Search and read notes from OpenClaw with writes disabled by default. Version 1.0.3 includes a security fix for how the plugin reads and indexes note metadata. [Obsidian Vault](https://clawhub.ai/jeffsteinbok/plugins/carapace-obsidian)
- **Folder access without a restart.** Agent Filesystem Guard lets you grant an agent read-only or read-write access to a specific folder while keeping its standard file tools confined to the workspace. Changes take effect immediately and survive restarts. [Security Model](https://octo.steinbok.net/security-model.html)
- **OpenClaw 2026.12.6 and 2026.12.10 on macOS.** Octo verified iMessage, Discord, Telegram, and scheduled jobs after the 2026.12.6 database migrations. For 2026.12.10, the upgrade checks also verify that the Gateway and five official plugins match the expected versions. [Health Check](https://octo.steinbok.net/healthcheck.html)

## Week of Nov 30 – Dec 6, 2026

- **Orca owns the engineering workflow.** Octo retired its OpenClaw Issue Lifecycle workflow and moved issue triage, implementation, and review into Orca. The Orca bot publishes changes under its own GitHub App identity, `octo-orca[bot]`. The refreshed docs homepage offers separate starting points for new and existing OpenClaw users, and the Engineering Harness guide shows how findings become independently reviewed fixes. [Home](https://octo.steinbok.net/) · [Engineering Harness](https://octo.steinbok.net/harness.html)
- **Discord approvals for low-risk work.** The public Orca Discord bridge posts approval cards and signs the responses so Orca can verify them against the pending question. High-risk approvals require the Orca app. [Orca Discord bridge](https://github.com/JeffSteinbok/orca-discord-bridge)
- **A dedicated relay between Orca and OpenClaw.** Orca can ask Octo questions through a read-only relay agent with its own workspace and a limited set of tools. [Security Model](https://octo.steinbok.net/security-model.html)
- **OpenClaw 2026.12.3 on macOS.** Octo upgraded to OpenClaw 2026.12.3 and added an independent watchdog that can report when the Gateway stops responding. With WhatsApp retired, Octo's chat channels are iMessage, Discord, and Telegram. [Agents & Channels](https://octo.steinbok.net/agents-channels.html) · [Health Check](https://octo.steinbok.net/healthcheck.html)

## Earlier months

- [November 2026](releases/2026-11.html)
- [October 2026](releases/2026-10.html)
- [July 2026](releases/2026-07.html)
- [June 2026](releases/2026-06.html)
- [May 2026](releases/2026-05.html)
- [April 2026](releases/2026-04.html)
- [March 2026](releases/2026-03.html)
