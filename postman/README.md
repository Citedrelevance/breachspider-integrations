# BreachSpider Postman collection

Import `BreachSpider.postman_collection.json` in Postman (**Import > File**). Leave the `apiKey` collection variable empty
to run against the example devices in demo mode, or set it to your key (free trial at
https://breachspider.com/developers).

Requests: health ping; check a device; check several devices; check for changes (reuses the result hash); look up a
CVE; known exploited CVEs; find a vendor; find a product. Each request has tests.

Run from the command line:

```bash
npx newman@6.2.1 run BreachSpider.postman_collection.json
```

Regenerate the collection: `python3 build_collection.py`.
