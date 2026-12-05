# BreachSpider Postman collection

In Postman, choose **Import** and paste this link:

```
https://raw.githubusercontent.com/Citedrelevance/breachspider-integrations/main/postman/BreachSpider.postman_collection.json
```

Leave the `bearerToken` variable empty to use the example devices, or paste your API key. Get one with the
[free trial](https://breachspider.com/developers/start?from=github-postman): 14 days, 750 device checks, no card needed.

Run every request from the command line:

```bash
npx newman@6.2.1 run BreachSpider.postman_collection.json --delay-request 700
```

To rebuild the collection, run `python3 build_collection.py`.
