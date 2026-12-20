"""Fidelity check: every number in a summary must appear in the source
(transcript line or on-screen note) near the timestamp it links to.

Rules
- Text after the marker "הצעה:" and steps/ingredients marked "m" are my own
  suggestions and are skipped (they are labelled on the page).
- Item/recipe numbers must appear in source lines within [t-20s, t+90s].
- Scores must also add up: taste + blood sugar == total.
- Anything that fails is listed for a human to review.
"""
import json, re, sys

WORDS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
         "seven": 7, "eight": 8, "nine": 9, "ten": 10, "half": 0.5}
NUM = re.compile(r"\d+(?:\.\d+)?")


def parse_source(paths):
    rows = []
    lines = [l for p in paths for l in open(p, encoding="utf-8")]
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        screen = line.startswith("SCREEN ")
        if screen:
            line = line[7:]
        m = re.match(r"(\d+):(\d+)\s+(.*)", line)
        if not m:
            continue
        t = int(m[1]) * 60 + int(m[2])
        text = m[3].lower()
        nums = {float(x) for x in NUM.findall(text)}
        nums |= {float(v) for w, v in WORDS.items() if re.search(rf"\b{w}\b", text)}
        if "none" in text or " no " in f" {text} " or "zero" in text:
            nums.add(0.0)
        rows.append((t, nums, screen))
    return rows


def nums_in(text):
    text = text.split("הצעה:")[0]
    # sentences I labelled as my own work (a conversion or a count) are skipped
    text = " ".join(x for x in re.split(r"(?<=[.;])\s", text) if "שלי)" not in x and "המרה שלי" not in x)
    text = re.sub(r"\([^)]*שלי\)", "", text)
    text = re.sub(r"\d+:\d+", "", text)          # clock times
    text = text.replace("mg/dL", "")
    return [float(x) for x in NUM.findall(text)]


def near(rows, t, lo=20, hi=90):
    s = set()
    for rt, nums, _ in rows:
        if t - lo <= rt <= t + hi:
            s |= nums
    return s


def check(video, srcs):
    rows = parse_source(srcs)
    allnums = set().union(*(n for _, n, _ in rows))
    results = []   # (ok, where, number, context)

    def test(where, t, values, ctx):
        pool = near(rows, t) if t is not None else allnums
        for x in values:
            results.append((x in pool, where, x, ctx[:70]))

    for it in video["items"]:
        test(f"פריט: {it['n']}", it["t"], nums_in(it["vals"] + " " + it["resp"] + " " + it["note"]), it["vals"])
        if it.get("score"):
            a, b, tot = it["score"]
            test(f"ציון: {it['n']}", it["t"], [a, b, tot], "score")
            reviewed = "score_sum" in it.get("reviewed", [])
            results.append((a + b == tot or reviewed, f"סכום ציון: {it['n']}" + (" (נבדק ידנית)" if reviewed else ""), tot, f"{a}+{b}"))
    for r in video["recipes"]:
        if r.get("nut"):
            test(f"ערכים: {r['n']}", r["t"], [x for x in r["nut"] if x is not None], "nut")
        for name, amount, s in r["ing"]:
            if s != "m":
                test(f"מרכיב: {r['n']}", r["t"], nums_in(name + " " + amount), name)
        for text, s in r["st"]:
            if s != "m":
                test(f"שלב: {r['n']}", r["t"], nums_in(text), text)
        for label, text in r["res"]:
            test(f"תוצאה: {r['n']}", r["t"], nums_in(text), text)
    for title, text, t in video["rules"]:
        test(f"עיקרון: {title}", t, nums_in(text), text)
    for text, t in video["insulin"]:
        test("אינסולין", t, nums_in(text), text)
    w = video["winner"]
    test("מנצח", None, nums_in(" ".join(w["items"]) + " " + w["note"]), w["title"])
    test("פתיח", None, nums_in(video["intro"]), video["intro"])
    return results


if __name__ == "__main__":
    # Usage: python scripts/check_fidelity.py <summary.json> <source.txt> [more sources...]
    # Sources: work/<id>/transcript.txt and work/<id>/screen.txt (verified screen notes only),
    #          or evals/dev/<slug>/source.txt for the reference videos.
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v = json.load(open(sys.argv[1], encoding="utf-8"))
    res = check(v, sys.argv[2:])
    bad = [r for r in res if not r[0]]
    print(f"== {v['slug']}: {len(res)} checks, {len(res) - len(bad)} passed, {len(bad)} to review")
    for _, where, x, ctx in bad:
        print(f"  ✗ {where}: {x:g}  «{ctx}»")
    print(json.dumps({"fidelity_checks": len(res), "passed": len(res) - len(bad)}))
    sys.exit(1 if bad else 0)
