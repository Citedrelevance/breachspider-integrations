# BreachSpider integrations

<p align="center"><img src="https://raw.githubusercontent.com/Citedrelevance/breachspider-integrations/main/assets/breachspider-logo-800w.jpg" alt="BreachSpider logo" width="400" height="225"></p>

Ready-to-use integrations for [BreachSpider](https://breachspider.com), which matches industrial (ICS/OT) and IT
devices to the CVEs that affect their exact firmware version, with the source and the vendor fix for each finding.

| Folder | Platform | Status |
|---|---|---|
| [postman/](postman/) | Postman: [open the public workspace](https://www.postman.com/breachspider-2399310/breachspider-api) | Every request tested against the live API |
| [zapier/](zapier/) | Zapier Platform app | Tested with Zapier's test harness against the live API; schema valid |
| [power-automate/](power-automate/) | Microsoft Power Automate, Logic Apps and Copilot Studio | Connector files ready; responses checked against the live API; not yet tested in Power Automate |
| [huggingface-space/](huggingface-space/) | Hugging Face Space (Gradio + MCP) | Functions tested against the live API; MCP schema checked |
| [dify/](dify/) | Dify (custom tool or MCP) | Setup guide; not yet tested in Dify |
| [make/](make/) | Make (HTTP module) | Setup guide; not yet tested in Make |

Other integrations live in their own repositories:
[MCP server](https://github.com/Citedrelevance/breachspider-mcp) ·
[n8n node](https://github.com/Citedrelevance/n8n-nodes-breachspider) ·
[Node-RED nodes](https://github.com/Citedrelevance/node-red-contrib-breachspider) ·
[LangChain tools](https://github.com/Citedrelevance/langchain-breachspider) · CrewAI, OpenAI Agents SDK and Google ADK examples in the [MCP repo](https://github.com/Citedrelevance/breachspider-mcp/tree/main/examples).

**Try without a key:** every integration here falls back to a public demo token (`POST /api/v1/auth/demo-token`),
which checks the published example devices only. For your own devices get a key (free 14-day trial) at
https://breachspider.com/developers.

API docs: https://breachspider.com/docs/api/overview/ · OpenAPI: https://breachspider.com/openapi.json

## Free trial and plans

[Start a free 14-day trial](https://breachspider.com/developers/start?from=github-integrations): 750 device checks, no card needed.
Monthly plans cover every integration: [see plans and pricing](https://breachspider.com/developers/pricing).
