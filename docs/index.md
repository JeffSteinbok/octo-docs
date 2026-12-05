---
layout: default
title: Home
nav_order: 1
---

<div class="hero" markdown="0">
  <img src="{{ site.baseurl }}/assets/images/Octo_trimmed_tools.png" alt="Octo" />
  <h1>All About Octo</h1>
  <p class="tagline">A self-hosted personal assistant built on OpenClaw.</p>
</div>

[OpenClaw](https://openclaw.ai) connects AI agents to messaging apps and tools. Its Gateway runs the agents, routes messages, and enforces their tool policies. Octo is one OpenClaw setup that adds integrations for mail, calendars, packages, and home automation, along with decision gates, scheduled checks, and a separate engineering bot.

**Platform.** Octo runs OpenClaw 2026.12.3 on macOS. These instructions describe that setup and may need changes on Linux. iMessage and the LaunchAgent examples use macOS features.

## Start here

### New to OpenClaw

1. Read [Agents & Channels](agents-channels) to see how a person reaches an agent and how access is scoped.
2. Follow the [OpenClaw getting-started guide](https://docs.openclaw.ai/start/getting-started) and get one agent responding in a channel you already use.
3. Pick one read-only integration from [Plugins](plugins), such as ICS Calendar for reading events from a published feed, and give the agent only the tools that workflow needs. [Skills](skills) shows how to write reusable instructions once you have a task worth repeating.

### Already running OpenClaw

1. [Decision Models](decision-models) shows how small, typed judgments drive gates and how to start in log-only mode.
2. [Robots](harness/robots) explains how Octo·Orca handles engineering work and exchanges guarded messages with OpenClaw.
3. [Octo MCP](mcp) explains how outside assistants get scoped tools through the OAuth-protected bridge.
4. [Security Model](security-model) covers per-agent tools, identity checks, and trust boundaries.
5. [Plugins](plugins) lists integrations to reuse and links to public source where available.

See the [Engineering Harness](harness) for the self-improvement loop, from weekly reviews and incidents to independently reviewed fixes. [Release Notes](release-notes.html) tracks what changed, and [About These Docs](about-docs) explains how the site is generated.
