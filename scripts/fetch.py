"""Fetch the raw material for one YouTube video into work/<id>/.

What it produces (all under work/<id>/, which git ignores):
  info.json         title, duration, date, chapters, description, caption kinds
  transcript.txt    "M:SS text" lines; first line says if captions are manual or auto
  frames/           one JPEG every --interval seconds (640 px wide); the video file is deleted
  sheets/           contact sheets: 16 frames per image, each labelled with its time
  manifest.json     what was fetched, counts, and the frame <-> time mapping

Deliberately slow: yt-dlp sleeps between requests, one video per run.
Already-fetched steps are skipped, so a re-run costs nothing.

Usage:
  python scripts/fetch.py <video-id or URL> [--interval 3] [--no-video]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
YTDLP = [sys.executable, "-m", "yt_dlp", "--no-playlist",
         "--sleep-requests", "2", "--sleep-interval", "5", "--max-sleep-interval", "15"]


def video_id(arg):
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", arg)
    return m[1] if m else arg


def run(args, **kw):
    print(">", " ".join(str(a) for a in args[:6]), "...")
    r = subprocess.run(args, **kw)
    if r.returncode:
        sys.exit(f"Command failed ({r.returncode}). If yt-dlp warns about a JavaScript runtime, "
                 "check that Deno is installed (deno --version) and run: "
                 'python -m pip install -U "yt-dlp[default]"')
    return r


def fetch_info(url, out):
    p = out / "info.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    r = run(YTDLP + ["-J", "--skip-download", url], capture_output=True, text=True, encoding="utf-8")
    full = json.loads(r.stdout)
    info = {k: full.get(k) for k in ("id", "title", "duration", "upload_date", "chapters", "description",
                                      "channel", "webpage_url")}
    info["manual_caption_langs"] = sorted((full.get("subtitles") or {}).keys())
    info["auto_caption_langs"] = sorted((full.get("automatic_captions") or {}).keys())
    p.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    return info


def json3_lines(path, window=8.0):
    """Turn YouTube json3 captions into lines of about `window` seconds."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    lines, cur, start = [], [], None
    for ev in data.get("events", []):
        segs = ev.get("segs")
        if not segs:
            continue
        t = ev.get("tStartMs", 0) / 1000
        text = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
        if not text:
            continue
        if start is None:
            start = t
        cur.append(text)
        if t - start >= window:
            lines.append((start, " ".join(cur)))
            cur, start = [], None
    if cur:
        lines.append((start, " ".join(cur)))
    return lines


def fetch_transcript(url, out, info):
    p = out / "transcript.txt"
    if p.exists():
        return p.read_text(encoding="utf-8").splitlines()[0]
    manual = [l for l in info["manual_caption_langs"] if l == "en" or l.startswith("en-")]
    kind = "manual" if manual else "auto"
    lang = manual[0] if manual else "en"
    flag = "--write-subs" if manual else "--write-auto-subs"
    run(YTDLP + [flag, "--sub-langs", lang, "--sub-format", "json3", "--skip-download",
                 "-o", str(out / "subs.%(ext)s"), url])
    files = list(out.glob("subs*.json3"))
    if not files:
        sys.exit("No English captions were downloaded. Check info.json for the caption languages.")
    rows = json3_lines(files[0])
    header = f"# captions: {kind} ({lang}) - {info['title']}"
    body = [f"{int(t // 60)}:{int(t % 60):02d} {text}" for t, text in rows]
    p.write_text("\n".join([header] + body) + "\n", encoding="utf-8")
    return header


def fetch_frames(url, out, interval):
    frames = out / "frames"
    if frames.exists() and any(frames.iterdir()):
        return sorted(frames.glob("f_*.jpg"))
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg was not found. Install it, open a new terminal, and run again.")
    run(YTDLP + ["-f", "bv*[height<=480][ext=mp4]/bv*[height<=480]/w", "-o", str(out / "video.%(ext)s"), url])
    video = next(out.glob("video.*"))
    frames.mkdir(exist_ok=True)
    run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf", f"fps=1/{interval},scale=640:-2",
         "-q:v", "4", str(frames / "f_%05d.jpg")])
    video.unlink()   # keep only the frames
    return sorted(frames.glob("f_*.jpg"))


def frame_time(i, interval):
    """ffmpeg's fps filter takes the frame in the middle of each interval:
    f_00001 is at interval/2 s, f_00002 at interval*1.5 s, ... (measured on a test clock)."""
    return (i - 1) * interval + interval // 2


def contact_sheets(out, frames, interval, cols=4, rows=4, w=320, h=180):
    sheets = out / "sheets"
    if sheets.exists() and any(sheets.iterdir()):
        return sorted(sheets.glob("*.jpg"))
    sheets.mkdir(exist_ok=True)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    per = cols * rows
    made = []
    for s in range(0, len(frames), per):
        sheet = Image.new("RGB", (cols * w, rows * h), "white")
        d = ImageDraw.Draw(sheet)
        for k, f in enumerate(frames[s:s + per]):
            idx = int(f.stem.split("_")[1])
            t = frame_time(idx, interval)
            x, y = (k % cols) * w, (k // cols) * h
            sheet.paste(Image.open(f).resize((w, h)), (x, y))
            label = f"{t // 60}:{t % 60:02d}  {f.stem}"
            d.rectangle([x, y, x + 190, y + 28], fill="black")
            d.text((x + 6, y + 3), label, fill="yellow", font=font)
        p = sheets / f"sheet_{s // per + 1:03d}.jpg"
        sheet.save(p, quality=80)
        made.append(p)
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--interval", type=int, default=3, help="seconds between frames")
    ap.add_argument("--no-video", action="store_true", help="captions only, no frames")
    a = ap.parse_args()
    vid = video_id(a.video)
    url = f"https://www.youtube.com/watch?v={vid}"
    out = ROOT / "work" / vid
    out.mkdir(parents=True, exist_ok=True)

    info = fetch_info(url, out)
    header = fetch_transcript(url, out, info)
    frames, sheets = [], []
    if not a.no_video:
        frames = fetch_frames(url, out, a.interval)
        sheets = contact_sheets(out, frames, a.interval)
    manifest = {
        "id": vid, "title": info["title"], "duration": info["duration"], "upload_date": info["upload_date"],
        "captions": "manual" if "manual" in header else "auto",
        "transcript_lines": sum(1 for _ in open(out / "transcript.txt", encoding="utf-8")) - 1,
        "interval_s": a.interval, "frames": len(frames), "sheets": len(sheets),
        "frame_time_rule": "f_N is at (N-1)*interval + interval//2 seconds",
        "chapters": [{"t": int(c["start_time"]), "title": c["title"]} for c in (info.get("chapters") or [])],
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
