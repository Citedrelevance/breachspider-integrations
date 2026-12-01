---
title: BreachSpider
emoji: 🕷️
colorFrom: green
colorTo: gray
sdk: gradio
sdk_version: 6.32.0
app_file: app.py
pinned: false
license: mit
short_description: Exact-version CVE checks for ICS/OT and IT devices
tags:
  - mcp-server
  - security
  - cve
---

# BreachSpider

Find the CVEs that affect an industrial (ICS/OT) or IT device at its **exact firmware version**, with the source and
the vendor fix for each finding. This Space is also an MCP server: agents can call `check_device` and `lookup_cve` at
`https://<space-url>/gradio_api/mcp/`.

Runs in demo mode (published example devices) unless the Space owner sets the `BREACHSPIDER_API_KEY` secret. Get a key
(free 14-day trial) at https://breachspider.com/developers. API docs: https://breachspider.com/docs/api/overview/

Tested 2026-12-01 with gradio 6.32.0: both functions against the live API in demo mode, and the MCP schema lists both
tools.
