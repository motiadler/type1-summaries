# ADR-002: yt-dlp, slowly, on the user's machine

**Context.** Spike 1 showed that key values appear only on screen, so captions alone are not enough. Direct caption endpoints returned empty (token required); browser automation was slow and unreliable.
**Options.** yt-dlp captions + low-res video for frames; captions only; manual paste.
**Decision.** yt-dlp with sleeps, one video per run, captions + video up to 480p. Frames every 3 s, then the video file is deleted. Chosen by the user on 2026-12-20, knowing that YouTube's terms forbid downloading and that YouTube may block temporarily.
**Requirements.** Since yt-dlp 2025.11.12, YouTube needs an external JS runtime (Deno) and the yt-dlp-ejs component (`pip install "yt-dlp[default]"`).
**Consequences.** Breaks when YouTube changes something: update with `python -m pip install -U "yt-dlp[default]"`. If blocked: stop, wait, never bypass.
**Reversibility.** High: only `fetch.py` depends on it.
