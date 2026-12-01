# BreachSpider in Make

Until a native Make app exists, use Make's built-in **HTTP > Make a request** module. Not yet tested inside Make.

| Setting | Value |
|---|---|
| URL | `https://breachspider.com/api/v1/assets/correlate-cves` |
| Method | POST |
| Headers | `Authorization: Bearer bs_live_...` (store the key in a Make connection or keychain, not in the scenario) |
| Body type | Raw, JSON |
| Request content | `{"assets":[{"asset_id":"{{1.asset_id}}","vendor":"{{1.vendor}}","product":"{{1.product}}","version":"{{1.version}}"}]}` |
| Parse response | Yes |

Map `data.results[]` into later modules: each result has `resolution.status`, `needs_review`, `cves[]` (with
`applicability`, `fix.action`, `references.vendor_advisories`) and `result_hash`. Route on: resolution not `resolved`
or `needs_review = true` -> review (never clean); any `cves[].applicability = CONFIRMED_AFFECTED` -> affected.

Up to 25 devices per call on a trial key. For repeat checks, store `result_hash` and call
`POST /api/v1/assets/correlate-cves/check`. Free trial key: https://breachspider.com/developers
