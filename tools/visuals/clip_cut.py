#!/usr/bin/env python3
"""Fair-use movie, interview, and B-roll short clip cutter via yt-dlp + ffmpeg."""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CLIPS_DIR = REPO_ROOT / "assets" / "clips"


def find_ytdlp():
    preferred = Path.home() / ".local" / "bin" / "yt-dlp"
    if preferred.exists():
        return str(preferred)
    found = shutil.which("yt-dlp")
    if not found:
        raise SystemExit("yt-dlp not found on system")
    return found


def search_clips(query, count=6):
    ytdlp = find_ytdlp()
    cmd = [ytdlp, f"ytsearch{count}:{query}", "--dump-json", "--no-warnings", "--flat-playlist"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    for idx, line in enumerate(res.stdout.splitlines(), 1):
        if not line.strip():
            continue
        data = json.loads(line)
        dur = data.get("duration_string") or data.get("duration") or "?"
        url = data.get("url") or f"https://www.youtube.com/watch?v={data.get('id', '')}"
        print(f"[{idx:02d}] ({dur}) {data.get('title', 'Untitled')[:72]} | {data.get('channel', '')}\n     {url}")


def detect_crop(video_path):
    """Run ffmpeg cropdetect to automatically strip black letterbox bars."""
    cmd = [
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-vf", "cropdetect=24:16:0", "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    matches = re.findall(r"crop=\d+:\d+:\d+:\d+", res.stderr)
    return matches[-1] if matches else None


def cut_clip(url, start, end, out_path, max_seconds=8.0, strip_bars=True, keep_audio=False, preview=True):
    ytdlp = find_ytdlp()
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    def to_sec(ts):
        if ":" not in str(ts):
            return float(ts)
        parts = [float(p) for p in str(ts).split(":")]
        if len(parts) == 2:
            return parts[0] * 60 + parts[1]
        if len(parts) == 3:
            return parts[0] * 3600 + parts[1] * 60 + parts[2]
        return float(ts)

    s_sec, e_sec = to_sec(start), to_sec(end)
    if e_sec <= s_sec:
        raise SystemExit(f"End ({end}) must be greater than Start ({start})")
    if e_sec - s_sec > max_seconds:
        raise SystemExit(f"Clip span {e_sec - s_sec:.2f}s exceeds fair-use cap ({max_seconds}s); tighten start/end")

    with tempfile.TemporaryDirectory() as tmp:
        raw_tpl = str(Path(tmp) / "raw.%(ext)s")
        dl_cmd = [
            ytdlp,
            "--download-sections", f"*{start}-{end}",
            "--force-keyframes-at-cuts",
            "-f", "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best[height<=1080]",
            "--merge-output-format", "mp4",
            "-o", raw_tpl,
            url,
        ]
        subprocess.run(dl_cmd, check=True)
        files = list(Path(tmp).glob("raw.*"))
        if not files:
            raise SystemExit("yt-dlp produced no video file for section")
        raw_file = files[0]

        vf_parts = []
        if strip_bars:
            crop = detect_crop(raw_file)
            if crop:
                vf_parts.append(crop)
        vf_parts.append("scale=trunc(iw/2)*2:trunc(ih/2)*2")

        ff_cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(raw_file),
            "-vf", ",".join(vf_parts),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        ]
        if keep_audio:
            ff_cmd.extend(["-c:a", "aac", "-b:a", "128k"])
        else:
            ff_cmd.append("-an")
        ff_cmd.append(str(out_path))
        subprocess.run(ff_cmd, check=True)

    print(f"Saved clean clip ({e_sec - s_sec:.2f}s) -> {out_path}")
    if preview:
        prev_path = out_path.with_suffix(".preview.jpg")
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(out_path),
            "-vf", "select='eq(n\\,2)+eq(n\\,15)+eq(n\\,30)',scale=480:-1,tile=3x1",
            "-frames:v", "1", str(prev_path),
        ], check=False)
        if prev_path.exists():
            print(f"Saved 3-frame preview -> {prev_path}")


def main():
    ap = argparse.ArgumentParser(description="Search and cut short fair-use clips into assets/clips/.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="List candidate YouTube videos")
    p_search.add_argument("query")
    p_search.add_argument("--count", type=int, default=6)

    p_cut = sub.add_parser("cut", help="Download a 1-8s slice and auto-crop black bars")
    p_cut.add_argument("--url", required=True)
    p_cut.add_argument("--start", required=True, help="Start timestamp (e.g. 0:42 or 42.5)")
    p_cut.add_argument("--end", required=True, help="End timestamp (e.g. 0:46 or 46.0)")
    p_cut.add_argument("--slug", required=True, help="Filename without extension under assets/clips/")
    p_cut.add_argument("--out", help="Optional explicit output path")
    p_cut.add_argument("--max-seconds", type=float, default=8.0)
    p_cut.add_argument("--keep-audio", action="store_true")
    p_cut.add_argument("--no-crop", action="store_true")
    p_cut.add_argument("--no-preview", action="store_true")

    args = ap.parse_args()
    if args.cmd == "search":
        search_clips(args.query, count=args.count)
    elif args.cmd == "cut":
        out = Path(args.out) if args.out else CLIPS_DIR / f"{args.slug}.mp4"
        cut_clip(
            args.url, args.start, args.end, out,
            max_seconds=args.max_seconds,
            strip_bars=not args.no_crop,
            keep_audio=args.keep_audio,
            preview=not args.no_preview,
        )


if __name__ == "__main__":
    main()
