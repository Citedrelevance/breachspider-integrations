"""BreachSpider Hugging Face Space: exact-version CVE checks for ICS/OT and IT devices.

The app is also an MCP server (Gradio `mcp_server=True`), so agents can call `check_device` and `lookup_cve`.
Without the BREACHSPIDER_API_KEY secret it runs in demo mode: the published example devices only.
"""

import os
import re

import breachspider
import gradio as gr

EXAMPLES = [
    ["Moxa", "EDS-518A", "V3.5"],
    ["Siemens", "SCALANCE XC208", "V4.2.0"],
    ["Siemens", "SCALANCE X200", "5.2.0"],
    ["Rockwell Automation", "1756-EN2TR Series C", "11.002"],
    ["Schneider Electric", "EGX150/Link150 Ethernet Gateway", "5.0.24"],
    ["ABB", "AC500 CPU Firmware", "3.8.0"],
]
NOTES = {
    "affected": "At least one CVE is confirmed for this exact version. Each finding gives its source and the fix.",
    "needs_review": "The device could not be checked completely. This is not a clean result.",
    "no_confirmed_cves": "No CVE is confirmed for this version. This is not a statement that the device is secure.",
}
_client = None


def _sdk() -> breachspider.Client:
    global _client
    if _client is None:
        key = os.environ.get("BREACHSPIDER_API_KEY", "").strip()
        _client = breachspider.Client(key) if key else breachspider.Client.demo()
    return _client


def _rec(v):
    return v if isinstance(v, dict) else {}


def check_device(vendor: str, product: str, version: str) -> dict:
    """Find the CVEs that affect an industrial (ICS/OT) or IT device at its exact firmware version.

    Args:
        vendor: Manufacturer as the inventory writes it, for example "Moxa".
        product: Model or product as the inventory writes it, or an order number. No CPE needed.
        version: Firmware or software version, for example "V3.5".

    Returns:
        assessment (affected, needs_review or no_confirmed_cves; needs_review is never a clean result), the matched
        product, and each CVE with its reason, severity, known-exploited flag, vendor fix and advisory.
    """
    vendor, product, version = (s.strip() for s in (vendor or "", product or "", version or ""))
    if not (vendor and product and version):
        raise gr.Error("Vendor, product and version are all required.")
    body = {"assets": [{"asset_id": "SPACE-DEVICE", "vendor": vendor, "product": product, "version": version}],
            "options": {"include_capec": False}}
    try:
        r = _sdk().request("POST", "/api/v1/assets/correlate-cves", json=body)["data"]["results"][0]
    except breachspider.exceptions.BreachSpiderError as e:  # e.g. a non-example device in demo mode
        raise gr.Error(str(e)) from None
    resolution = _rec(r.get("resolution"))
    cves = []
    for c in r.get("cves") or []:
        fix, refs = _rec(c.get("fix")), _rec(c.get("references"))
        cves.append({
            "cve_id": c.get("cve_id"),
            "applicability": c.get("applicability"),
            "reason": c.get("applicability_reason") or c.get("priority_reason"),
            "severity": _rec(_rec(c.get("scoring")).get("cvss")).get("severity"),
            "known_exploited": _rec(c.get("exploitation")).get("kev_flagged") is True,
            "fix": fix.get("action"),
            "fix_document": fix.get("document"),
            "vendor_advisories": [_rec(a).get("url") for a in refs.get("vendor_advisories") or []],
        })
    confirmed = [c for c in cves if c["applicability"] == "CONFIRMED_AFFECTED"]
    if resolution.get("status") != "resolved" or r.get("needs_review") is True:
        assessment = "needs_review"
    else:
        assessment = "affected" if confirmed else "no_confirmed_cves"
    return {
        "assessment": assessment,
        "note": NOTES[assessment],
        "matched": f"{_rec(resolution.get('vendor')).get('name') or ''} {_rec(resolution.get('product')).get('name') or ''}".strip(),
        "confirmed_cves": len(confirmed),
        "cves": cves,
    }


def lookup_cve(cve_id: str) -> dict:
    """Look up one CVE by id: CVSS, EPSS, CISA known-exploited status, affected vendors and products.

    Args:
        cve_id: A CVE id such as "CVE-2024-9137".

    Returns:
        The CVE record.
    """
    cve = (cve_id or "").strip().upper()
    if not re.match(r"^CVE-\d{4}-\d{4,}$", cve):
        raise gr.Error("Enter a CVE id such as CVE-2024-9137.")
    try:
        return _sdk().request("GET", f"/api/v1/cves/{cve}")["data"]
    except breachspider.exceptions.BreachSpiderError as e:
        raise gr.Error(str(e)) from None


with gr.Blocks(title="BreachSpider") as demo:
    gr.Markdown(
        "# BreachSpider\nFind the CVEs that affect an industrial (ICS/OT) or IT device at its **exact firmware "
        "version**, with the source and the vendor fix for each finding. This Space runs in demo mode (example "
        "devices below) unless its owner sets `BREACHSPIDER_API_KEY`. Get a key (free 14-day trial): "
        "https://breachspider.com/developers"
    )
    with gr.Tab("Check a device"):
        v, p, ver = gr.Textbox(label="Vendor"), gr.Textbox(label="Product"), gr.Textbox(label="Version")
        out = gr.JSON(label="Result")
        gr.Button("Check").click(check_device, [v, p, ver], out)
        gr.Examples(EXAMPLES, [v, p, ver])
    with gr.Tab("Look up a CVE"):
        cid = gr.Textbox(label="CVE ID", value="CVE-2024-9137")
        cout = gr.JSON(label="CVE")
        gr.Button("Look up").click(lookup_cve, cid, cout)

if __name__ == "__main__":
    demo.launch(mcp_server=True)
