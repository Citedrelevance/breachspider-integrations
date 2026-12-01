'use strict';

const { BASE_URL } = require('../shared');

const perform = async (z, bundle) => {
  const cveId = String(bundle.inputData.cve_id || '').trim().toUpperCase();
  if (!/^CVE-\d{4}-\d{4,}$/.test(cveId)) {
    throw new z.errors.Error(`"${cveId.slice(0, 40)}" is not a CVE id. Use the form CVE-2024-9137.`, 'InvalidData', 400);
  }
  const response = await z.request({ url: `${BASE_URL}/api/v1/cves/${cveId}`, method: 'GET', skipThrowForStatus: true });
  if (response.status === 404) return [];
  response.throwForStatus();
  const c = response.data.data || {};
  const scoring = c.scoring || {};
  const exploitation = c.exploitation || {};
  return [
    {
      id: c.cve_id,
      cve_id: c.cve_id,
      title: c.title || null,
      description: c.description || null,
      cvss_score: (scoring.cvss && scoring.cvss.score) || null,
      severity: (scoring.cvss && scoring.cvss.severity) || null,
      epss_score: (scoring.epss && scoring.epss.score) || null,
      known_exploited: exploitation.kev_flagged === true,
      breachspider_url: (c._links && c._links.html) || null,
    },
  ];
};

module.exports = {
  key: 'find_cve',
  noun: 'CVE',
  display: {
    label: 'Find CVE',
    description: 'Finds one CVE by id, with CVSS, EPSS and CISA known-exploited status.',
  },
  operation: {
    inputFields: [{ key: 'cve_id', label: 'CVE ID', required: true, helpText: 'For example `CVE-2024-9137`.' }],
    perform,
    sample: {
      id: 'CVE-2024-9137',
      cve_id: 'CVE-2024-9137',
      title: 'Missing authentication in Moxa service',
      description: 'The affected product lacks an authentication check when sending commands to the server.',
      cvss_score: 9.4,
      severity: 'CRITICAL',
      epss_score: 0.0085,
      known_exploited: false,
      breachspider_url: 'https://breachspider.com/ics-cve/CVE-2024-9137',
    },
    outputFields: [
      { key: 'cve_id', label: 'CVE ID' },
      { key: 'cvss_score', label: 'CVSS Score', type: 'number' },
      { key: 'severity', label: 'Severity' },
      { key: 'known_exploited', label: 'Known Exploited', type: 'boolean' },
    ],
  },
};
