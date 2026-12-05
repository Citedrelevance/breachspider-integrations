"""Fails when the Postman collection and the public API specification do not list the same endpoints.

Run: curl -s https://breachspider.com/openapi.json | python3 check_sync.py
"""
import json
import re
import sys
from pathlib import Path

spec = json.load(sys.stdin)
col = json.loads((Path(__file__).parent / "BreachSpider.postman_collection.json").read_text())


def norm(path):
    return re.sub(r"\{[^}]+\}|:[a-z_]+", "{}", path)


want = {f"{m.upper()} {norm(p)}" for p, ops in spec["paths"].items() for m in ops}
have = [f"{r['request']['method']} {norm('/' + '/'.join(r['request']['url']['path']))}" for f in col["item"] for r in f["item"]]
missing, extra, double = want - set(have), set(have) - want, {x for x in have if have.count(x) > 1}
for label, found in (("missing from Postman", missing), ("not in the specification", extra), ("listed twice", double)):
    for x in sorted(found):
        print(f"{label}: {x}")
if missing or extra or double:
    sys.exit(1)
print(f"in sync: {len(have)} endpoints")
