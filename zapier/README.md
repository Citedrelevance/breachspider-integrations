# BreachSpider for Zapier

A Zapier Platform app (CLI, `zapier-platform-core` 19.3.0):

- **Check Device for Vulnerabilities** (action): vendor, product, version, optional asset id. Returns an `assessment`
  (`affected`, `needs_review`, `no_confirmed_cves`), the matched product, counts, confirmed CVE ids and each CVE with
  reason, severity, known-exploited flag, fix and vendor advisory, plus `result_hash`.
- **Find CVE** (search): one CVE by id with CVSS, EPSS and known-exploited status.
- Connection: BreachSpider API key (Bearer), tested against `GET /api/v1/health`.

`needs_review` is not a clean result, and `no_confirmed_cves` is not a statement that a device is secure.

## Test

```bash
npm install
npm test        # Zapier test harness against the production API with a public demo token (no key needed)
```

## Publish (Zapier account required)

```bash
npx zapier-platform-cli@19.3.0 login
npx zapier-platform-cli@19.3.0 register "BreachSpider"   # once; creates the integration in your Zapier account
npx zapier-platform-cli@19.3.0 push                      # uploads this version (private)
```

Then test it in the Zapier editor, invite beta users, and submit for public listing from the Zapier developer platform
(https://developer.zapier.com). Zapier's public-listing review checks branding, help text, sample data and a working
test account; give the reviewers a trial API key from https://breachspider.com/developers.
