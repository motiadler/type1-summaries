"""Validate every data/videos/*.json against the schema and write docs/data/videos.json.

Usage: python scripts/build_site.py
Fails if a summary breaks the schema or points to an image that is not in docs/img/.
"""
import json, sys
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
schema = json.loads((ROOT / "schema" / "video.schema.json").read_text(encoding="utf-8"))
val = Draft202012Validator(schema)
videos, errors = [], []
for p in sorted((ROOT / "data" / "videos").glob("*.json")):
    v = json.loads(p.read_text(encoding="utf-8"))
    for e in val.iter_errors(v):
        errors.append(f"{p.name}: {'/'.join(map(str, e.path))}: {e.message}")
    imgs = [v.get("hero"), v["winner"].get("img")] + [r.get("img") for r in v["recipes"]]
    for i in filter(None, imgs):
        if not (ROOT / "docs" / "img" / f"{i}.jpg").exists():
            errors.append(f"{p.name}: missing image docs/img/{i}.jpg")
    videos.append(v)
if errors:
    sys.exit("Build stopped:\n  " + "\n  ".join(errors))
videos.sort(key=lambda v: v.get("order", 99))
(ROOT / "docs" / "data" / "videos.json").write_text(json.dumps(videos, ensure_ascii=False), encoding="utf-8")
print(f"Built docs/data/videos.json with {len(videos)} videos: " + ", ".join(v["slug"] for v in videos))
