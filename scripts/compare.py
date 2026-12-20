"""Compare a newly generated summary with a reference summary (the dev set).

Usage: python scripts/compare.py evals/runs/rice.json data/videos/rice.json
Measures:
  coverage   - share of reference items found in the new one (matched by time, +-30 s)
  colour     - share of matched items with the same green/yellow/red
  numbers    - share of the reference's numbers that also appear in the new summary
"""
import json, re, sys

new, ref = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
NUM = re.compile(r"\d+(?:\.\d+)?")


def nums(v):
    s = json.dumps({k: v[k] for k in ("items", "recipes", "rules", "insulin")}, ensure_ascii=False)
    s = re.sub(r'"t": \d+', "", s)
    return set(NUM.findall(s))


matched, same = [], 0
for r in ref["items"]:
    m = min(new["items"], key=lambda n: abs(n["t"] - r["t"]), default=None)
    if m and abs(m["t"] - r["t"]) <= 30:
        matched.append((r, m))
        same += m["b"] == r["b"]
missing = [r["n"] for r in ref["items"] if r not in [a for a, _ in matched]]
rn, nn = nums(ref), nums(new)
report = {
    "coverage": f"{len(matched)}/{len(ref['items'])}",
    "colour_agreement": f"{same}/{len(matched)}",
    "numbers_found": f"{len(rn & nn)}/{len(rn)}",
    "missing_items": missing,
    "colour_differences": [f"{a['n']}: ref {a['b']} / new {b['b']}" for a, b in matched if a["b"] != b["b"]],
    "extra_items": len(new["items"]) - len(matched),
}
print(json.dumps(report, ensure_ascii=False, indent=1))
