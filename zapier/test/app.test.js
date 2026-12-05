'use strict';

// Runs the app through Zapier's test harness against the production API with a public demo token (example devices
// only), so no real key is needed.

const zapier = require('zapier-platform-core');
const App = require('../index');

const appTester = zapier.createAppTester(App);
zapier.tools.env.inject();

let demoToken;
beforeAll(async () => {
  const res = await fetch('https://breachspider.com/api/v1/auth/demo-token', { method: 'POST' });
  demoToken = (await res.json()).token;
});

const bundle = (inputData) => ({ authData: { api_key: demoToken }, inputData });

describe('BreachSpider Zapier app', () => {
  test('auth test passes with a valid token', async () => {
    await expect(appTester(App.authentication.test, bundle({}))).resolves.toBeDefined();
  });

  test('auth test uses an endpoint free trial keys can call', () => {
    expect(new URL(App.authentication.test.url).pathname).toMatch(/^\/api\/v1\/cves\/CVE-\d{4}-\d{4,}$/);
  });

  test('auth test fails with a wrong key', async () => {
    await expect(
      appTester(App.authentication.test, { authData: { api_key: 'bs_live_wrong' }, inputData: {} }),
    ).rejects.toThrow(/401/);
  });

  test('Check Device returns an assessment and findings', async () => {
    const result = await appTester(
      App.creates.check_device.operation.perform,
      bundle({ vendor: 'Moxa', product: 'EDS-518A', version: 'V3.5', asset_id: 'SWITCH-01' }),
    );
    expect(result.asset_id).toBe('SWITCH-01');
    expect(result.resolution_status).toBe('resolved');
    expect(['affected', 'needs_review', 'no_confirmed_cves']).toContain(result.assessment);
    expect(result.cves.length).toBeGreaterThan(0);
    expect(result.result_hash).toMatch(/^sha256:/);
  });

  test('Find CVE returns the CVE', async () => {
    const results = await appTester(App.searches.find_cve.operation.perform, bundle({ cve_id: 'cve-2024-9137' }));
    expect(results[0].cve_id).toBe('CVE-2024-9137');
  });

  test('Find CVE refuses a malformed id', async () => {
    await expect(
      appTester(App.searches.find_cve.operation.perform, bundle({ cve_id: '../health' })),
    ).rejects.toThrow(/is not a CVE id/);
  });
});
