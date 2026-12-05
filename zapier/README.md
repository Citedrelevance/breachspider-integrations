# BreachSpider for Zapier

A Zapier Platform app (CLI, `zapier-platform-core` 19.3.0):

- **Check Device for Vulnerabilities** (action): vendor, product, version, optional asset id. Returns an `assessment`
  (`affected`, `needs_review`, `no_confirmed_cves`), the matched product, counts, confirmed CVE ids and each CVE with
  reason, severity, known-exploited flag, fix and vendor advisory, plus `result_hash`.
- **Find CVE** (search): one CVE by id with CVSS, EPSS and known-exploited status.
- Connection: BreachSpider API key (Bearer), tested with one CVE lookup, which every kind of key can call.

`needs_review` is not a clean result, and `no_confirmed_cves` is not a statement that a device is secure.

## Test

```bash
npm install
npm test        # Zapier test harness against the production API with a public demo token (no key needed)
```

## Publish (Zapier account required)

Needs Node 22 and a deploy key from the Zapier developer platform in `ZAPIER_DEPLOY_KEY` (never commit it).

```bash
npx zapier-platform-cli@19.3.0 register "BreachSpider"   # once; creates the private app
npx zapier-platform-cli@19.3.0 push                      # uploads this version
```

Public listing also needs a live Zap run for each action, real users with live Zaps and a test account for Zapier's
reviewers. See [Zapier's publishing requirements](https://docs.zapier.com/platform/publish/integration-publishing-requirements).
