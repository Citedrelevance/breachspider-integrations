"""Builds BreachSpider.postman_collection.json (Postman collection v2.1). Run: python3 build_collection.py

One request per public endpoint. With no key the collection uses a public demo token (example devices only).
examples.json holds the saved responses: real answers for the example devices, plus documented errors.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
EX = json.loads((HERE / "examples.json").read_text())
SITE = "https://breachspider.com"
START = f"{SITE}/developers/start?from=postman"

PRE = r"""
// With no key, use a public demo token (example devices only). It is kept for 23 hours.
const key = (pm.variables.get('bearerToken') || '').trim();
if (!key) {
  const saved = pm.collectionVariables.get('demoToken');
  if (saved && Date.now() < Number(pm.collectionVariables.get('demoUntil') || 0)) {
    pm.variables.set('bearerToken', saved);
  } else {
    pm.sendRequest({ url: pm.variables.get('baseUrl') + '/api/v1/auth/demo-token', method: 'POST' }, (err, res) => {
      if (err || res.code !== 200) { console.warn('Demo access is busy. Wait a minute and send again.'); return; }
      const t = res.json().token;
      pm.collectionVariables.set('demoToken', t);
      pm.collectionVariables.set('demoUntil', String(Date.now() + 23 * 3600 * 1000));
      pm.variables.set('bearerToken', t);
    });
  }
}
""".strip().splitlines()

# Keys that cannot use a request get a clear reason instead of a confusing failure.
GUARD = [
    "const body = pm.response.json();",
    "const err = body.error || {};",
    "if (pm.response.code !== 200) { console.warn((err.code || pm.response.code) + ': ' + (err.message || '')); }",
    "const blocked = pm.response.code === 403 || (pm.response.code === 404 && %s);",
]
OK = ["pm.test('Status is 200', () => pm.response.to.have.status(200));"]
DATA = ["pm.test('Response has data', () => pm.expect(body).to.have.property('data'));"]


def tests(checks, gated=False, needs_env=False):
    if not gated:
        return ["const body = pm.response.json();"] + OK + DATA + checks
    g = [x.replace("%s", "true" if needs_env else "false") for x in GUARD]
    return g + ["if (blocked) {", "  pm.test.skip('Your current access does not include this request. See its description.', () => {});",
                "} else {"] + ["  " + x for x in OK + DATA + checks] + ["}"]


def saved(name, key, request, status):
    e = EX[key]
    return {"name": name, "originalRequest": request, "status": status, "code": e["code"],
            "_postman_previewlanguage": "json", "header": [{"key": "Content-Type", "value": "application/json"}],
            "body": json.dumps(e["body"], indent=2, ensure_ascii=False)}


def req(name, method, path, desc, test, body=None, query=(), auth=True, form=None, examples=(), path_vars=()):
    url = {"raw": "{{baseUrl}}" + path, "host": ["{{baseUrl}}"], "path": path.strip("/").split("/")}
    if path_vars:
        url["variable"] = [{"key": k, "value": v, "description": d} for k, v, d in path_vars]
    if query:
        on = [(k, v) for k, v, d, x in query if x]
        if on:
            url["raw"] += "?" + "&".join(f"{k}={v}" for k, v in on)
        url["query"] = [{"key": k, "value": v, "description": d, **({} if x else {"disabled": True})} for k, v, d, x in query]
    r = {"method": method, "header": [{"key": "Accept", "value": "application/json"}], "url": url, "description": desc}
    if not auth:
        r["auth"] = {"type": "noauth"}
    if body is not None:
        r["header"].append({"key": "Content-Type", "value": "application/json"})
        r["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2), "options": {"raw": {"language": "json"}}}
    if form:
        r["body"] = {"mode": "formdata", "formdata": form}
    names = {200: "OK", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 422: "Unprocessable Entity", 429: "Too Many Requests"}
    return {"name": name, "request": r,
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": test}}],
            "response": [saved(n, k, r, names[EX[k]["code"]]) for n, k in examples]}


DEVICE = {"asset_id": "SWITCH-01", "vendor": "Moxa", "product": "EDS-518A", "version": "V3.5"}
CHECK = EX["check"]["body"]["data"]["results"][0]
WIN = {"asset_id": "WIN-01", "os_product": "Windows Server 2019 Standard", "edition_id": "ServerStandard",
       "os_build": "10.0.17763.6189", "architecture": "x64", "installation_type": "Server",
       "collected_at": "2026-12-01T10:00:00Z"}
PAGE = [("page", "1", "Page number.", False), ("per_page", "5", "Results per page, up to 100.", True)]
PRIVACY = "Never send host names, IP or MAC addresses, serial numbers, email addresses, user names or site names."
ALL = "**Works with:** no key (demo), the free trial and paid plans."
PAID = ("**Works with:** no key (demo) and paid plans. Free trial keys can't use this request. To try it, clear "
        "`bearerToken`.")
WIN_ACCESS = "**Works with:** paid plans. Demo access and free trial keys can't use this request."
SBOM_ACCESS = ("**Works with:** the free trial and paid plans. Demo access can't use this request: set `bearerToken` to "
               "your key.")
SBOM_CDX = {"bomFormat": "CycloneDX", "specVersion": "1.5", "components": [
    {"type": "firmware", "name": "EDS-518A", "version": "V3.5", "supplier": {"name": "Moxa"}},
    {"type": "library", "name": "openssl", "version": "1.1.1k", "cpe": "cpe:2.3:a:openssl:openssl:1.1.1k:*:*:*:*:*:*:*"}]}
SBOM_SPDX = {"spdxVersion": "SPDX-2.3", "SPDXID": "SPDXRef-DOCUMENT", "name": "plc-image", "packages": [
    {"SPDXID": "SPDXRef-fw", "name": "EDS-518A", "versionInfo": "V3.5", "supplier": "Organization: Moxa"}]}
ENV_ACCESS = ("**Works with:** customers who keep their inventory in the BreachSpider web app. API plans don't include "
              "this. Use Check Windows hosts instead, which stores nothing.")

items = [
    {"name": "1. Start here", "description": "Works without a key and on the free trial. Send these in order.", "item": [
        req("Check devices", "POST", "/api/v1/assets/correlate-cves",
            "Find the CVEs that affect a device at its exact firmware version, with the fix and the vendor's advisory.\n\n"
            "Send the vendor, product and version as your inventory writes them.\n\n" + ALL + " Demo access covers the "
            "example devices only.\n\n**Cost:** 1 device check per distinct device. **Batch size:** 25 devices on the free "
            "trial, up to 200 on paid plans.\n\n**Reading the result:** `resolution.status` says whether the device was "
            "identified. `coverage` and `warnings` say what could not be checked. A result with no CVEs does not mean the "
            "device is secure.\n\n" + PRIVACY + " Use a neutral `asset_id` such as PLC-01.",
            tests(["const r = body.data.results[0];",
                   "pm.test('Device was identified', () => pm.expect(r.resolution.status).to.eql('resolved'));",
                   "pm.test('Result can be re-checked later', () => pm.expect(r.result_hash).to.match(/^sha256:/));",
                   "pm.collectionVariables.set('resultHash', r.result_hash);",
                   "pm.collectionVariables.set('statusHash', r.status_hash);"]),
            body={"assets": [DEVICE]},
            examples=[("Affected device", "check"), ("Demo access: not an example device", "e403"),
                      ("Missing product", "e422"), ("Invalid key", "e401"), ("Too many requests", "e429")]),
        req("Check for changes", "POST", "/api/v1/assets/correlate-cves/check",
            "Ask whether anything changed since an earlier check. It costs a tenth of a device check.\n\nSend the "
            "`result_hash` and `status_hash` from Check devices. This collection fills them in for you.\n\n" + ALL,
            tests(["pm.test('Says whether it changed', () => pm.expect(body.data.results[0].changed).to.be.a('boolean'));"]),
            body={"assets": [{**DEVICE, "result_hash": "{{resultHash}}", "status_hash": "{{statusHash}}"}]},
            examples=[("Nothing changed", "changes")]),
        req("Get a CVE", "GET", "/api/v1/cves/:cve_id",
            "One CVE with its severity, exploit probability (EPSS), known-exploited status, affected products and "
            "references.\n\n" + ALL,
            tests(["pm.test('Returned a CVE', () => pm.expect(body.data.cve_id).to.match(/^CVE-/));"]),
            path_vars=[("cve_id", "CVE-2024-9137", "The CVE ID.")],
            examples=[("CVE found", "cve"), ("CVE not found", "e404")]),
        req("Check that the API is up", "GET", "/api/v1/health/ping", "No key needed.",
            ["pm.test('API is up', () => pm.response.to.have.status(200));"], auth=False, examples=[("API is up", "ping")]),
    ]},
    {"name": "2. Search CVEs and products", "description": PAID, "item": [
        req("Search CVEs", "GET", "/api/v1/cves", "Search and filter CVEs.\n\n" + PAID, tests([], gated=True),
            query=[("vendor", "moxa", "Vendor name.", True), ("severity", "CRITICAL", "CRITICAL, HIGH, MEDIUM or LOW.", True),
                   ("protocol", "modbus", "Industrial protocol.", False), ("kev", "true", "Known-exploited CVEs only.", False)] + PAGE,
            examples=[("Two critical Moxa CVEs", "cves")]),
        req("List known-exploited CVEs", "GET", "/api/v1/cves/kev",
            "CVEs in the CISA Known Exploited Vulnerabilities catalog.\n\n" + PAID, tests([], gated=True),
            query=[("sort", "date_added", "date_added (newest first) or cvss.", True)] + PAGE,
            examples=[("Newest entries", "kev")]),
        req("List a vendor's CVEs", "GET", "/api/v1/cves/vendor/:slug", "CVEs for one vendor, highest score first.\n\n" + PAID,
            tests([], gated=True), query=PAGE, path_vars=[("slug", "moxa", "The vendor's `slug` from Find a vendor.")],
            examples=[("Moxa", "vendor")]),
        req("List a protocol's CVEs", "GET", "/api/v1/cves/protocol/:name",
            "CVEs linked to one industrial protocol. `protocol.name` in the response says which protocol was used. A short or "
            "empty list does not mean the protocol is secure.\n\n" + PAID,
            tests(["pm.test('Found CVEs', () => pm.expect(body.total).to.be.above(0));"], gated=True), query=PAGE, path_vars=[("name", "modbus", "For example modbus, bacnet, opc-ua or ethernet-ip.")],
            examples=[("Modbus", "protocol")]),
        req("Find a vendor", "GET", "/api/v1/catalog/vendors", "Find a vendor's `id` and `slug`.\n\n" + PAID,
            tests(["if (body.data.length) { pm.collectionVariables.set('vendorId', String(body.data[0].id)); }"], gated=True),
            query=[("q", "moxa", "Part of the vendor name.", True)], examples=[("Moxa", "vendors")]),
        req("Find a product", "GET", "/api/v1/catalog/products", "Find a vendor's products, as BreachSpider names them.\n\n" + PAID,
            tests([], gated=True), query=[("vendor_id", "{{vendorId}}", "The `id` from Find a vendor.", True),
                                          ("q", "EDS-518A", "Part of the product name.", True)],
            examples=[("EDS-518A", "products")]),
    ]},
    {"name": "3. Windows hosts", "description": WIN_ACCESS, "item": [
        req("Check Windows hosts", "POST", "/api/v2/assets/check-windows",
            "Find the missing Microsoft updates and open CVEs for a Windows host, from its build number. Nothing about the "
            "host is stored.\n\n" + WIN_ACCESS + "\n\n**Cost:** 1 device check per host. **Batch size:** up to 25 hosts.\n\n" + PRIVACY,
            tests(["const h = body.data.assets[0];", "if (h) { pm.collectionVariables.set('winHash', h.result_hash); }"], gated=True),
            body={"windows_hosts": [WIN]}, examples=[("Windows Server 2019", "windows")]),
        req("Check Windows hosts for changes", "POST", "/api/v2/assets/check-windows/changes",
            "Ask whether a Windows host's result changed. Send Check Windows hosts first. It costs a tenth of a device "
            "check.\n\n" + WIN_ACCESS, tests([], gated=True),
            body={"windows_hosts": [{**WIN, "result_hash": "{{winHash}}"}]}, examples=[("Change check", "winchanges")]),
    ]},
    {"name": "4. Web app inventory (Windows)", "description": ENV_ACCESS, "item": [
        req("Save and check Windows hosts", "POST", "/api/v2/assets/correlate",
            "Check Windows hosts and save the results in one of your environments. Needs a read and write key.\n\n" + ENV_ACCESS,
            tests([], gated=True, needs_env=True), body={"environment_id": 0, "windows_hosts": [WIN]}),
        req("Save and check Windows hosts from CSV", "POST", "/api/v2/assets/correlate-csv",
            "The same as Save and check Windows hosts, from a CSV file. Columns: asset_id, os_product, edition_id, "
            "display_version, os_build, architecture, installation_type, installed_kbs, kb_source, esu_enrolled, "
            "collected_at.\n\n" + ENV_ACCESS, tests([], gated=True, needs_env=True),
            form=[{"key": "environment_id", "value": "0", "type": "text", "description": "Your environment's ID."},
                  {"key": "hosts", "type": "file", "src": [], "description": "CSV file of hosts."}]),
        req("Read saved Windows results", "GET", "/api/v2/assets/results", "Read the saved results for an environment.\n\n" + ENV_ACCESS,
            tests([], gated=True, needs_env=True), query=[("environment_id", "0", "Your environment's ID.", True),
                                                          ("known_exploited_only", "true", "Known-exploited CVEs only.", False)]),
    ]},
    {"name": "5. SBOMs", "description": SBOM_ACCESS, "item": [
        req("Check an SBOM", "POST", "/api/v1/assets/correlate-sbom",
            "Check the components of a software bill of materials: CycloneDX (JSON 1.2 to 1.6) or SPDX (JSON 2.2 / 2.3, "
            "JSON-LD 3.0), sent as `sbom`.\n\nEach unique component (vendor, product, version) is checked like a device. "
            "Each result lists the SBOM components it covers in `sbom_components`, and `data.sbom` summarizes the document "
            "and lists skipped components with the reason. Nothing is stored.\n\n" + SBOM_ACCESS + "\n\n**Cost:** 1 device "
            "check per unique component. **Size:** up to your plan's devices per request (200 at most); for larger SBOMs "
            "use Read an SBOM, then Check devices in groups.\n\nPeople, email addresses and network identifiers in the "
            "SBOM are never used or echoed.",
            tests(["pm.test('Components were checked', () => pm.expect(body.data.results).to.be.an('array').that.is.not.empty);",
                   "pm.test('Each result lists its SBOM components', () => pm.expect(body.data.results[0].sbom_components).to.be.an('array'));",
                   "pm.test('SBOM summary returned', () => pm.expect(body.data.sbom.components_mapped).to.be.a('number'));"],
                  gated=True),
            body={"sbom": SBOM_CDX}),
        req("Read an SBOM", "POST", "/api/v1/assets/sbom-to-assets",
            "Read a CycloneDX or SPDX JSON SBOM into device records without checking them: `assets` to send to Check "
            "devices, and `components` mapping each `asset_id` back to the SBOM entries.\n\n" + SBOM_ACCESS +
            "\n\n**Cost:** free; no device checks. Nothing is stored.",
            tests(["pm.test('Device records returned', () => pm.expect(body.data.assets).to.be.an('array').that.is.not.empty);",
                   "pm.test('Components map back to the SBOM', () => pm.expect(body.data.components).to.be.an('array'));"],
                  gated=True),
            body={"sbom": SBOM_SPDX}),
    ]},
]

DESCRIPTION = f"""Find the CVEs that affect industrial (ICS/OT) and IT devices at their exact firmware version. Each finding comes with its source, and with the fix and vendor advisory where known.

## Try it now, no account needed

Open **1. Start here**, choose **Check devices** and select **Send**. With no key, requests use demo access, which covers these example devices:

- Moxa EDS-518A V3.5
- Siemens SCALANCE XC208 V4.2.0
- Siemens SCALANCE X200 5.2.0
- Rockwell Automation 1756-EN2TR Series C 11.002
- Schneider Electric EGX150/Link150 Ethernet Gateway 5.0.24
- ABB AC500 CPU Firmware 3.8.0

## Check your own devices

1. [Start the free trial]({START}): 14 days, 750 device checks, no card needed.
2. Copy your API key. It starts with `bs_live_`.
3. Fork this collection, open its **Variables** tab and paste the key into `bearerToken`. Keep your fork private, and never share or publish a key.

## What each kind of access includes

| | No key (demo) | Free trial | Paid API plans |
|---|---|---|---|
| Check devices, check for changes, get a CVE | Example devices | Yes | Yes |
| Search CVEs and products | Yes | No | Yes |
| Windows hosts | No | No | Yes |
| Devices per request | 6 | 25 | 25 to 200 |

The four plan types and their monthly allowances are on the [pricing page]({SITE}/developers/pricing). Device checks stop when an allowance runs out. There is no automatic overage charge.

**Rate limits:** 60 requests a minute per key. Without a key, 60 a minute per IP address.

## Reading results honestly

- `resolved` means the device was identified. Anything else needs a person to check it.
- Always read `coverage` and `warnings`. They say what could not be checked.
- No CVEs found does not mean a device is secure.

## Errors

Every error has a `code`, a `message`, and an `action` that says what to do. Retry only when `retryable` is true, after `retry_after_seconds`. [All error codes]({SITE}/docs/getting-started/error-codes/)

## Help

[Developer page]({SITE}/developers) · [Pricing]({SITE}/developers/pricing) · [API documentation]({SITE}/docs/api/overview/) · [Support]({SITE}/support)
""".replace("The four plan types and their", "Plans and their")

collection = {
    "info": {"name": "BreachSpider API", "_postman_id": "6f3e2f0a-5b1e-4d0c-9e57-6b9c2b7a0d11", "description": DESCRIPTION,
             "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
    "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{bearerToken}}", "type": "string"}]},
    "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": PRE}}],
    "variable": [
        {"key": "baseUrl", "value": SITE},
        {"key": "bearerToken", "value": "", "description": "Your API key. Leave empty for demo access."},
        {"key": "resultHash", "value": CHECK["result_hash"]}, {"key": "statusHash", "value": CHECK["status_hash"]},
        {"key": "vendorId", "value": "11418"}, {"key": "winHash", "value": "sha256:" + "0" * 64},
        {"key": "demoToken", "value": ""}, {"key": "demoUntil", "value": ""},
    ],
    "item": items,
}
out = HERE / "BreachSpider.postman_collection.json"
out.write_text(json.dumps(collection, indent=2, ensure_ascii=False) + "\n")
print(f"wrote {out}: {sum(len(f['item']) for f in items)} requests")
