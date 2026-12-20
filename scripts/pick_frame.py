"""Copy the frame closest to a time into docs/img/<name>.jpg for the site.

Usage: python scripts/pick_frame.py <video-id> <M:SS or seconds> <name>
Example: python scripts/pick_frame.py FcrAweFVE-I 7:42 rice-cauli
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
vid, t, name = sys.argv[1], sys.argv[2], sys.argv[3]
sec = int(t.split(":")[0]) * 60 + int(t.split(":")[1]) if ":" in t else int(t)
m = json.loads((ROOT / "work" / vid / "manifest.json").read_text(encoding="utf-8"))
iv = m["interval_s"]
n = max(1, round((sec - iv // 2) / iv) + 1)
src = ROOT / "work" / vid / "frames" / f"f_{n:05d}.jpg"
if not src.exists():
    sys.exit(f"No frame at {t} ({src.name})")
dst = ROOT / "docs" / "img" / f"{name}.jpg"
shutil.copy(src, dst)
print(f"{src.name} ({(n - 1) * iv + iv // 2} s) -> {dst.relative_to(ROOT)}")
