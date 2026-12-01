'use strict';

const BASE_URL = 'https://breachspider.com';

const NOTES = {
  affected: 'At least one CVE is confirmed for this exact version. Each finding gives its source and the fix.',
  needs_review:
    'The device could not be checked completely (product not resolved, matched only as a family, or the version could not be compared). This is not a clean result.',
  no_confirmed_cves:
    'No CVE is confirmed for this version in the sources BreachSpider holds. This is not a statement that the device is secure.',
};

const rec = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
const txt = (v) => (typeof v === 'string' && v.trim() !== '' ? v : null);

// Flattens one device result for Zapier (flat fields map well into later steps). Unresolved or review-flagged
// results are needs_review, never clean.
function summarize(r, id) {
  const resolution = rec(r.resolution);
  const status = txt(resolution.status) || 'unresolved';
  const cves = (Array.isArray(r.cves) ? r.cves : []).map((c) => {
    const scoring = rec(c.scoring);
    const fix = rec(c.fix);
    const refs = rec(c.references);
    return {
      cve_id: txt(c.cve_id),
      applicability: txt(c.applicability),
      reason: txt(c.applicability_reason) || txt(c.priority_reason),
      severity: txt(rec(scoring.cvss).severity),
      cvss_score: typeof rec(scoring.cvss).score === 'number' ? rec(scoring.cvss).score : null,
      known_exploited: rec(c.exploitation).kev_flagged === true,
      fix_action: txt(fix.action),
      fix_document: txt(fix.document),
      vendor_advisory: (Array.isArray(refs.vendor_advisories) ? refs.vendor_advisories : [])
        .map((a) => txt(rec(a).url))
        .filter(Boolean)[0] || null,
      breachspider_url: txt(refs.breachspider_url),
    };
  });
  const confirmed = cves.filter((c) => c.applicability === 'CONFIRMED_AFFECTED');
  const assessment =
    status !== 'resolved' || r.needs_review === true
      ? 'needs_review'
      : confirmed.length > 0
        ? 'affected'
        : 'no_confirmed_cves';
  return {
    id: id || txt(r.asset_id) || 'device',
    asset_id: txt(r.asset_id),
    assessment,
    assessment_note: NOTES[assessment],
    resolution_status: status,
    matched_vendor: txt(rec(resolution.vendor).name),
    matched_product: txt(rec(resolution.product).name),
    confirmed_cves: confirmed.length,
    known_exploited_cves: confirmed.filter((c) => c.known_exploited).length,
    confirmed_cve_ids: confirmed.map((c) => c.cve_id).join(', '),
    cves,
    result_hash: txt(r.result_hash),
    status_hash: txt(r.status_hash),
  };
}

module.exports = { BASE_URL, summarize };
