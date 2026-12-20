# ADR-004: Static site: one HTML template + JSON data

**Context.** Personal use, a handful to a few dozen videos, maintained by one person.
**Decision.** `docs/index.html` (no framework, no build step) reads `docs/data/videos.json`, which `build_site.py` assembles from `data/videos/*.json` after schema validation. Hash routing (`#rice`). Time links open YouTube with `cc_load_policy=1&cc_lang_pref=iw&hl=iw` (tested in a desktop browser on 2026-12-20; not yet tested in the YouTube phone app).
**Consequences.** Adding a video = adding a JSON file. Look and content are separate, so changing the design never touches data.
**Reversibility.** High.
