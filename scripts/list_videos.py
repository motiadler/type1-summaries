"""List the channel's videos into data/catalog.json and mark the likely food videos.

Usage: python scripts/list_videos.py
The "food" flag is only a guess from the title. Check it, and edit data/catalog.json by hand.
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANNEL = "https://www.youtube.com/@typeonetalks/videos"
FOOD = re.compile(r"\b(food|eat|breakfast|rice|pasta|bread|fruit|vegetable|side dish|snack|dessert|alcohol|"
                  r"diet|meal|sugar substitute|sweetener|fast food|potato|nuts?|cheese|chocolate|drink)", re.I)

r = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "-J", "--sleep-requests", "2", CHANNEL],
                   capture_output=True, text=True, encoding="utf-8")
if r.returncode:
    sys.exit(r.stderr[-2000:])
entries = json.loads(r.stdout).get("entries", [])
path = ROOT / "data" / "catalog.json"
old = {v["id"]: v for v in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
cat = []
for e in entries:
    prev = old.get(e["id"], {})
    cat.append({"id": e["id"], "title": e.get("title"), "duration": e.get("duration"),
                "food": prev.get("food", bool(FOOD.search(e.get("title") or ""))),
                "status": prev.get("status", "new")})
path.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
food = [v for v in cat if v["food"]]
print(f"{len(cat)} videos, {len(food)} look like food videos:")
for v in food:
    print(f"  {v['id']}  {v['status']:<8} {v['title']}")
