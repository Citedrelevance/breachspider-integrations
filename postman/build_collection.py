"""Builds BreachSpider.postman_collection.json (Postman collection v2.1).

Run: python3 build_collection.py
The collection works without a key: when the `apiKey` variable is empty, a collection pre-request script mints a
public demo token (POST /api/v1/auth/demo-token), which checks the published example devices only.
"""
import json
from pathlib import Path

BASE = "{{baseUrl}}"

PRE_REQUEST = r"""
// Use your API key when set; otherwise mint a public demo token (example devices only, 24 h).
const key = pm.collectionVariables.get('apiKey') || pm.environment.get('apiKey');
if (key) {
  pm.collectionVariables.set('token', key);
} else if (!pm.collectionVariables.get('demoToken')) {
  pm.sendRequest({ url: pm.collectionVariables.get('baseUrl') + '/api/v1/auth/demo-token', method: 'POST' }, (err, res) => {
    if (!err && res.code === 200) {
      pm.collectionVariables.set('demoToken', res.json().token);
      pm.collectionVariables.set('token', res.json().token);
    }
  });
} else {
  pm.collectionVariables.set('token', pm.collectionVariables.get('demoToken'));
}
""".strip().splitlines()

ENVELOPE_TEST = [
    "pm.test('status 200', () => pm.response.to.have.status(200));",
    "const body = pm.response.json();",
    "pm.test('API envelope with data', () => { pm.expect(body).to.have.property('api'); pm.expect(body).to.have.property('data'); });",
]


def req(name, method, path, description, body=None, tests=(), query=None, auth=True):
    url = {"raw": f"{BASE}{path}", "host": [BASE], "path": [p for p in path.split("?")[0].strip("/").split("/")]}
    if query:
        url["raw"] += "?" + "&".join(f"{k}={v}" for k, v in query)
        url["query"] = [{"key": k, "value": v} for k, v in query]
    item = {
        "name": name,
        "request": {
            "method": method,
            "header": [{"key": "Accept", "value": "application/json"}],
            "url": url,
            "description": description,
        },
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": list(tests)}}],
    }
    if not auth:
        item["request"]["auth"] = {"type": "noauth"}
    if body is not None:
        item["request"]["header"].append({"key": "Content-Type", "value": "application/json"})
        item["request"]["body"] = {"mode": "raw", "raw": json.dumps(body, indent=2),
                                   "options": {"raw": {"language": "json"}}}
    return item


DEVICE = {"asset_id": "SWITCH-01", "vendor": "Moxa", "product": "EDS-518A", "version": "V3.5"}

items = [
    req("Health ping", "GET", "/api/v1/health/ping", "Answers without a key.", auth=False,
        tests=["pm.test('status 200', () => pm.response.to.have.status(200));"]),
    {
        "name": "Devices",
        "item": [
            req("Check a device", "POST", "/api/v1/assets/correlate-cves",
                "CVEs that affect one device at its exact version, each with the affected range, its source and the "
                "vendor fix. Send vendor, product and version as your inventory writes them (no CPE). Use a neutral "
                "asset_id; never host names, IP or MAC addresses or serial numbers.",
                body={"assets": [DEVICE]},
                tests=ENVELOPE_TEST + [
                    "const r = body.data.results[0];",
                    "pm.test('device resolved', () => pm.expect(r.resolution.status).to.eql('resolved'));",
                    "pm.test('findings carry applicability and fix', () => { pm.expect(r.cves.length).to.be.above(0); pm.expect(r.cves[0]).to.have.property('applicability'); pm.expect(r.cves[0]).to.have.property('fix'); });",
                    "pm.test('result_hash returned', () => pm.expect(r.result_hash).to.match(/^sha256:/));",
                    "pm.collectionVariables.set('resultHash', r.result_hash);",
                    "pm.collectionVariables.set('statusHash', r.status_hash || '');",
                ]),
            req("Check several devices", "POST", "/api/v1/assets/correlate-cves",
                "Up to 25 devices per call on a trial key; one result per device.",
                body={"assets": [
                    DEVICE,
                    {"asset_id": "SWITCH-02", "vendor": "Siemens", "product": "SCALANCE XC208", "version": "V4.2.0"},
                    {"asset_id": "PLC-COMMS-01", "vendor": "Rockwell Automation", "product": "1756-EN2TR Series C",
                     "version": "11.002"},
                ]},
                tests=ENVELOPE_TEST + [
                    "pm.test('one result per device', () => pm.expect(body.data.results.length).to.eql(3));",
                ]),
            req("Check for changes", "POST", "/api/v1/assets/correlate-cves/check",
                "Re-checks devices by the result_hash of an earlier check (set by 'Check a device'). Much cheaper than "
                "a full check; send status_hash to also learn about known-exploited, lifecycle and firmware changes.",
                body={"assets": [{**DEVICE, "result_hash": "{{resultHash}}", "status_hash": "{{statusHash}}"}]},
                tests=ENVELOPE_TEST + [
                    "pm.test('unchanged since the check above', () => pm.expect(body.data.results[0].changed).to.eql(false));",
                ]),
        ],
    },
    {
        "name": "CVEs",
        "item": [
            req("Look up a CVE", "GET", "/api/v1/cves/CVE-2024-9137",
                "One CVE with CVSS, EPSS, CISA KEV status, affected vendors and products, and references.",
                tests=ENVELOPE_TEST + ["pm.test('the CVE asked for', () => pm.expect(body.data.cve_id).to.eql('CVE-2024-9137'));"]),
            req("Known exploited CVEs", "GET", "/api/v1/cves/kev",
                "CVEs in the CISA Known Exploited Vulnerabilities catalog, newest first.",
                query=[("per_page", "5")],
                tests=ENVELOPE_TEST + ["pm.test('a list', () => pm.expect(body.data).to.be.an('array'));"]),
        ],
    },
    {
        "name": "Catalog",
        "item": [
            req("Find a vendor", "GET", "/api/v1/catalog/vendors",
                "Vendor ids for catalog searches.", query=[("q", "moxa")],
                tests=ENVELOPE_TEST + ["pm.collectionVariables.set('vendorId', body.data[0].id);"]),
            req("Find a product", "GET", "/api/v1/catalog/products",
                "Products of one vendor as the catalog names them (vendor_id from 'Find a vendor').",
                query=[("vendor_id", "{{vendorId}}"), ("q", "EDS-518A")],
                tests=ENVELOPE_TEST),
        ],
    },
]

collection = {
    "info": {
        "name": "BreachSpider API",
        "_postman_id": "6f3e2f0a-5b1e-4d0c-9e57-6b9c2b7a0d11",
        "description": (
            "BreachSpider matches industrial (ICS/OT) and IT devices to the CVEs that affect their exact firmware "
            "version, with the source and vendor fix for each finding.\n\n"
            "**Try it without a key:** leave `apiKey` empty and the collection uses a public demo token, which "
            "checks the example devices only (Moxa EDS-518A V3.5, Siemens SCALANCE XC208 V4.2.0, Siemens SCALANCE "
            "X200 5.2.0, Rockwell 1756-EN2TR Series C 11.002, Schneider EGX150/Link150 5.0.24, ABB AC500 CPU "
            "Firmware 3.8.0).\n\n**Your own devices:** set `apiKey` (starts with `bs_live_`). Free 14-day trial key: "
            "https://breachspider.com/developers\n\nDocs: https://breachspider.com/docs/api/overview/ · OpenAPI: "
            "https://breachspider.com/openapi.json"
        ),
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{token}}", "type": "string"}]},
    "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": PRE_REQUEST}}],
    "variable": [
        {"key": "baseUrl", "value": "https://breachspider.com"},
        {"key": "apiKey", "value": "", "description": "Your BreachSpider API key. Leave empty for demo mode."},
        {"key": "token", "value": ""},
        {"key": "demoToken", "value": ""},
        {"key": "resultHash", "value": ""},
        {"key": "statusHash", "value": ""},
        {"key": "vendorId", "value": ""},
    ],
    "item": items,
}

out = Path(__file__).with_name("BreachSpider.postman_collection.json")
out.write_text(json.dumps(collection, indent=2) + "\n")
print(f"wrote {out}")
