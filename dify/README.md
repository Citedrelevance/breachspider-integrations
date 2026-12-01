# BreachSpider in Dify

Two ways to give Dify apps and agents the BreachSpider tools. Not yet tested inside a Dify instance; both use standard
Dify features.

## A. Custom tool from the OpenAPI description (API key)

1. **Tools > Custom > Create Custom Tool**.
2. Import from URL: `https://breachspider.com/openapi.json` (16 operations; the main one is
   `POST /api/v1/assets/correlate-cves`).
3. Authentication: **API Key**, header `Authorization`, value `Bearer bs_live_...` (free trial key at
   https://breachspider.com/developers).
4. Test with `{"assets":[{"asset_id":"SWITCH-01","vendor":"Moxa","product":"EDS-518A","version":"V3.5"}]}`.

## B. MCP server

Add the hosted MCP server in **Tools > MCP**: `https://mcp.breachspider.com/mcp` (sign-in with your BreachSpider account,
OAuth). Or run the local server (`pipx install breachspider-mcp`) with `BREACHSPIDER_API_KEY`.

A device result's `needs_review` is never a clean result; `no_confirmed_cves` is not a statement that a device is secure.
Use neutral asset ids (for example `PLC-01`), never host names, IP or MAC addresses or serial numbers.
