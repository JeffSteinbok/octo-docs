---
layout: default
title: About These Docs
nav_order: 12
---

# How Octo's Docs System Works

This page explains how [octo.steinbok.net](https://octo.steinbok.net) is built, from the source in the `octo` repo to the published site, and how to build something similar for your own OpenClaw instance.

---

## Overview

Most of Octo's public documentation is generated from the repo itself (plugin manifests, agent files, config, skills, cron jobs, service READMEs) rather than written by hand. A few pages, including this one, are hand-written Markdown files in the `octo` repo's `docs/` folder that the same pipeline publishes.

The pipeline runs when a push to `main` changes something the site is built from (the docs, the docs tools, plugin, service and lib folders, agent instructions and skills, top-level notes, the doc manifest), every Monday morning, and by hand. The weekly run picks up config and cron changes and memory counts, which change daily and don't start a build by themselves. Each run:

1. **Extract** — Python scripts read the repo and write structured JSON (the *bundle*)
2. **Redact** — secrets and private addresses are stripped from the bundle
3. **Render** — deterministic renderers turn the bundle into Jekyll Markdown pages
4. **Validate** — the rendered pages are scanned to make sure nothing private leaked
5. **Publish** — the rendered site is handed to the separate `octo-docs` repo, which commits it and deploys it with GitHub Pages

The separate Orca-Octo changelog automation runs Mondays at 8 a.m. Pacific
and prepares curated public release notes. The same push-triggered pipeline
publishes those notes when their source changes land on `main`.
It also generates the public [Release Notes Atom feed](https://octo.steinbok.net/release-notes.xml)
from the same highlights.

There is **no LLM in the pipeline**. Every step is deterministic, version-controlled and tested.

---

## Two repos

The system is split across two repos on purpose:

| Repo | Purpose |
|------|---------|
| `JeffSteinbok/octo` | Source of truth: plugins, config, agents, and the pipeline code |
| [`JeffSteinbok/octo-docs`](https://github.com/JeffSteinbok/octo-docs) | Hosts the published Jekyll site at octo.steinbok.net |

`octo` generates the docs; `octo-docs` publishes them. This means:

- `octo` can stay private while `octo-docs` is public
- The rendered output can be audited before it goes live
- The docs repo never contains raw source code

The handoff uses a GitHub Actions `repository_dispatch` event. `octo` uploads the rendered site as a `docs-site` artifact and sends a `docs-site-ready` event to `octo-docs`, which downloads the artifact, commits the pages and deploys the site.

---

## Choosing what to publish

A visibility manifest selects which plugins, services, skills, scheduled jobs, command-line tools, hooks and pages appear on the site. Entries can link to upstream docs or have a page rendered locally. The build rejects unrecognized manifest fields and external docs entries without a destination.

## From source to site

Extractors collect metadata such as plugin tool schemas, service descriptions, agent summaries and curated release notes. The redactor removes credentials, internal addresses and private repository links from that bundle. Renderers combine the sanitized data and selected handwritten guides into Jekyll Markdown. A second scan checks the rendered output before it can be published.

The publishing workflow receives the Markdown artifact, replaces generated page directories and commits the refreshed pages. GitHub Pages then deploys the site. See the [publishing workflow in octo-docs](https://github.com/JeffSteinbok/octo-docs/blob/main/.github/workflows/generate-docs.yml).

## Building your own

1. Keep a manifest of what can appear publicly and give each entry a useful summary and a public link where available.
2. Extract only the metadata you need. Write reader-facing notes for releases and features that need explanation.
3. Render pages deterministically and check the output for both sensitive values and inaccessible links.
4. Publish the checked Markdown through a separate Jekyll repository. GitHub documents [artifact-based Pages publishing](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
