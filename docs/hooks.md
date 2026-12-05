---
layout: default
parent: External Integrations
title: Hooks
nav_order: 3
---

# Hooks

A hook is a web address on the Gateway that another system calls when something happens, such as a doorbell press. Each call starts a turn for one agent, so Octo reacts to events as they happen instead of on a schedule (for timed work, see [Scheduled Tasks](scheduled-tasks)).

Every call to OpenClaw's hooks endpoint (`/hooks/...`) must carry OpenClaw's hooks token. Senders reach it in one of two ways:

- **Through the [Webhook Proxy](services/webhook-proxy)**, Home Assistant authenticates with its own route token. The proxy adds the Gateway hooks token before forwarding the event.
- **Directly**, for services on the home network that hold the hooks token themselves.

Apps that hold a conversation with Octo, rather than sending it events, are covered under [Connected Apps](connected-apps).

Octo publishes **1 hook**:

| | Hook | Endpoint | Description |
|---|------|----------|-------------|
| 🪝 | [Home Assistant Events](hooks/hass-hooks) | `/hooksproxy/hass` | Home Assistant reports motion, LLM Vision detections and doorbell presses through the Webhook Proxy; the hass-hooks agent texts the owner LLM Vision's description of the event, with a camera collage, over iMessage. |
