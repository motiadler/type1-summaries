# ADR-003: One skill + one verifier subagent + deterministic checks

**Context.** Simplest first. Spike 1 produced three good summaries with a single prompt pass, so no orchestrator is needed.
**Decision.**
- `summarize-video` skill (main context): writes the summary.
- `screen-verifier` subagent: the only separate agent. Justification: executor/checker separation for values read from images, which `check_fidelity.py` cannot verify (the screen notes would otherwise be the summarizer grading itself). It has Read/Write only and no view of the summarizer's reasoning.
- Deterministic: `check_fidelity.py` (numbers vs source, time window), `build_site.py` (JSON Schema), `compare.py` (dev regression).
**Ablation that must justify the verifier.** On the dev + holdout runs, count screen values the verifier rejected that were really wrong. If it catches 0 real errors across 6 videos, remove it and keep a human spot check.
**Known weakness.** `check_fidelity.py` matches numbers by value near a timestamp; a wrong number that happens to appear nearby passes (seen in spike 1: only the score-sum check caught it). Next step if errors slip through: match by field (carbs vs protein).
**Reversibility.** High.

**Eval leakage.** In dev regression runs the reference summary of the same video is forbidden by instruction only (it must stay readable as an example for the other videos). So dev runs show regression, not proof. The proof is the holdout set, which is blocked by a `deny` rule in settings.json.
