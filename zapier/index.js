'use strict';

const { BASE_URL } = require('./shared');
const checkDevice = require('./creates/check_device');
const findCve = require('./searches/find_cve');

const addBearer = (request, z, bundle) => {
  if (bundle.authData && bundle.authData.api_key) {
    request.headers = request.headers || {};
    request.headers.Authorization = `Bearer ${bundle.authData.api_key}`;
  }
  request.headers.Accept = 'application/json';
  return request;
};

// BreachSpider errors come as { error: { code, message, retryable } }: show the API's own message.
const handleErrors = (response, z) => {
  if (response.status >= 400 && !response.skipThrowForStatus) {
    const err = (response.data && response.data.error) || {};
    const message = `BreachSpider ${response.status}${err.code ? ' ' + err.code : ''}: ${err.message || 'request failed'}`;
    if (response.status === 401) throw new z.errors.RefreshAuthError(message);
    if (response.status === 429 || err.retryable === true) throw new z.errors.ThrottledError(message, 60);
    throw new z.errors.Error(message, err.code || 'ApiError', response.status);
  }
  return response;
};

module.exports = {
  version: require('./package.json').version,
  platformVersion: require('zapier-platform-core').version,

  authentication: {
    type: 'custom',
    fields: [
      {
        key: 'api_key',
        label: 'API Key',
        type: 'password',
        required: true,
        helpText:
          'Your BreachSpider API key (starts with `bs_live_`). Get one, including a free 14-day trial key, at [breachspider.com/developers](https://breachspider.com/developers).',
      },
    ],
    // A CVE lookup works with every kind of key, free trial keys included.
    test: { url: `${BASE_URL}/api/v1/cves/CVE-2024-9137`, method: 'GET' },
  },

  beforeRequest: [addBearer],
  afterResponse: [handleErrors],

  creates: { [checkDevice.key]: checkDevice },
  searches: { [findCve.key]: findCve },
};
