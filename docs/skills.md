---
layout: default
title: Skills
nav_order: 8
---

# Skills

Skills are instruction files (`SKILL.md`, written in Markdown) that teach an agent how to do a particular job: which tools to use, in what order, and what rules to follow. An agent loads a skill only when a task calls for it.

Unlike [plugins](plugins), skills don't add tools to an agent; they tell it how to use the tools it already has. Some come with scripts that the agent runs with its shell tool.

## 📦 Open Source

Select a skill to view its instructions on GitHub.

| | Skill | Used by | Description |
|---|-------|---------|-------------|
| 🔍 | [Agent Review](https://github.com/JeffSteinbok/openclaw-hub/tree/main/skills/agent-review) | `root` | Weekly review of session transcripts, tool failures, scheduled-job errors and memory files. Files a GitHub issue for each recurring problem it is confident about and sends a prioritized summary. |
| 📊 | [Usage Report](https://github.com/JeffSteinbok/openclaw-hub/tree/main/skills/usage-report) | `root` | Weekly report of model API usage and cost, broken down by agent, scheduled job and model. Rendered to PDF and posted to Discord. |
