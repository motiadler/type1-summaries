# ADR-001: Public repo + GitHub Pages from /docs

**Context.** The user wants the site in their own GitHub. On GitHub Free, Pages needs a public repository, and a Pages site is reachable by anyone with the URL. Private Pages sites need GitHub Enterprise Cloud.
**Options.** (a) Private repo, view locally. (b) Public repo + Pages. (c) Paid plan; the site would still be public.
**Decision.** (b), chosen by the user on 2026-12-20. Pages serves `/docs` from `main`, so no build workflow is needed.
**Consequences.** The summaries and the frames from the creator's videos are public at the URL. Mitigations: `noindex` meta on the page; raw material (`work/`) never committed. The user owns the copyright risk of public frames.
**Reversibility.** High: make the repo private and turn Pages off, and the code keeps working locally.
