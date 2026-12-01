'use strict';

const { BASE_URL, summarize } = require('../shared');

const perform = async (z, bundle) => {
  const d = bundle.inputData;
  const response = await z.request({
    url: `${BASE_URL}/api/v1/assets/correlate-cves`,
    method: 'POST',
    body: {
      assets: [
        {
          asset_id: (d.asset_id || '').trim() || 'DEVICE-1',
          vendor: d.vendor,
          product: d.product,
          version: d.version,
        },
      ],
      options: {
        confirmed_only: d.confirmed_only === true || d.confirmed_only === 'true',
        known_exploited_only: d.known_exploited_only === true || d.known_exploited_only === 'true',
        include_capec: false,
      },
    },
  });
  const results = (response.data && response.data.data && response.data.data.results) || [];
  return summarize(results[0] || {}, results[0] && results[0].result_hash);
};

module.exports = {
  key: 'check_device',
  noun: 'Device',
  display: {
    label: 'Check Device for Vulnerabilities',
    description:
      'Finds the CVEs that affect a device at its exact firmware version, with the source and the vendor fix for each.',
  },
  operation: {
    inputFields: [
      { key: 'vendor', label: 'Vendor', required: true, helpText: 'For example `Siemens`, `Moxa`.' },
      {
        key: 'product',
        label: 'Product',
        required: true,
        helpText: 'Model or product as your inventory writes it, or an order number. No CPE needed.',
      },
      { key: 'version', label: 'Version', required: true, helpText: 'Firmware or software version, for example `2.9.4`.' },
      {
        key: 'asset_id',
        label: 'Asset ID',
        required: false,
        helpText: 'A neutral label such as `PLC-01`. Never a host name, IP or MAC address or serial number.',
      },
      { key: 'confirmed_only', label: 'Confirmed CVEs Only', type: 'boolean', required: false, default: 'false' },
      {
        key: 'known_exploited_only',
        label: 'Known Exploited (CISA KEV) Only',
        type: 'boolean',
        required: false,
        default: 'false',
      },
    ],
    perform,
    sample: {
      id: 'sha256:ee5e58d4b621d3ce37f9f3df9b924b0cfa7006e2323daefd1d6f2b84c561756a',
      asset_id: 'SWITCH-01',
      assessment: 'affected',
      assessment_note:
        'At least one CVE is confirmed for this exact version. Each finding gives its source and the fix.',
      resolution_status: 'resolved',
      matched_vendor: 'Moxa',
      matched_product: 'EDS-518A',
      confirmed_cves: 3,
      known_exploited_cves: 0,
      confirmed_cve_ids: 'CVE-2024-9137, CVE-2024-9139, CVE-2023-4204',
      cves: [
        {
          cve_id: 'CVE-2024-9137',
          applicability: 'CONFIRMED_AFFECTED',
          reason: 'confirmed (affected 1.0 to 3.11)',
          severity: 'CRITICAL',
          cvss_score: 9.4,
          known_exploited: false,
          fix_action: 'upgrade to security patch 3.11.2 (from Moxa Technical Support)',
          fix_document: 'MPSA-241156',
          vendor_advisory: 'https://www.moxa.com/en/support/product-support/security-advisory/mpsa-241154',
          breachspider_url: 'https://breachspider.com/ics-cve/CVE-2024-9137',
        },
      ],
      result_hash: 'sha256:ee5e58d4b621d3ce37f9f3df9b924b0cfa7006e2323daefd1d6f2b84c561756a',
      status_hash: 'sha256:0fba2550d0f6931b8063579da0c530d9889d3d78d7f1132fc09ce51565ce4f88',
    },
    outputFields: [
      { key: 'assessment', label: 'Assessment (affected, needs_review, no_confirmed_cves)' },
      { key: 'assessment_note', label: 'Assessment Note' },
      { key: 'matched_vendor', label: 'Matched Vendor' },
      { key: 'matched_product', label: 'Matched Product' },
      { key: 'confirmed_cves', label: 'Confirmed CVEs', type: 'integer' },
      { key: 'known_exploited_cves', label: 'Known Exploited CVEs', type: 'integer' },
      { key: 'confirmed_cve_ids', label: 'Confirmed CVE IDs' },
      { key: 'result_hash', label: 'Result Hash' },
      { key: 'status_hash', label: 'Status Hash' },
    ],
  },
};
