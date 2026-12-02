#!/usr/bin/env python3
"""
Unified YouTube Research & Intelligence CLI (yt.py + yt.db)
Zero-API-key tool combining yt_intel.py (outliers, search, suggest, transcripts)
with ytb-research-skills (comments, watch contact sheets, --json) and SQLite caching.
"""

import argparse
import glob
import json
import os
import re
import sqlite3
import subprocess
import sys
import warnings
from datetime import datetime, timezone

warnings.filterwarnings("ignore", message=".*urllib3 v2 only supports OpenSSL.*")

import requests

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(TOOLS_DIR, "yt.db")
WATCH_DIR = os.path.join(TOOLS_DIR, "watch")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


# ---------------------------------------------------------------------------
# SQLite Cache Layer (yt.db)
# ---------------------------------------------------------------------------

def get_db():
    """Opens and initializes the local yt.db SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS videos (
            id TEXT PRIMARY KEY,
            channel TEXT,
            title TEXT,
            views_num INTEGER DEFAULT 0,
            views_str TEXT,
            age_str TEXT,
            vph REAL DEFAULT 0.0,
            outlier_mult REAL,
            url TEXT,
            updated_at TEXT
        );
        CREATE TABLE IF NOT EXISTS transcripts (
            video_id TEXT PRIMARY KEY,
            word_count INTEGER,
            text TEXT,
            updated_at TEXT
        );
        CREATE TABLE IF NOT EXISTS comments (
            video_id TEXT,
            author TEXT,
            likes INTEGER DEFAULT 0,
            text TEXT,
            updated_at TEXT,
            PRIMARY KEY (video_id, author, text)
        );
        """
    )
    return conn


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def save_videos(videos, channel_name=None):
    """Upserts video metrics into yt.db."""
    if not videos:
        return
    ts = now_iso()
    with get_db() as conn:
        for v in videos:
            conn.execute(
                """
                INSERT INTO videos (id, channel, title, views_num, views_str, age_str, vph, outlier_mult, url, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    channel=COALESCE(excluded.channel, videos.channel),
                    title=excluded.title,
                    views_num=CASE WHEN excluded.views_num > 0 THEN excluded.views_num ELSE videos.views_num END,
                    views_str=COALESCE(excluded.views_str, videos.views_str),
                    age_str=COALESCE(excluded.age_str, videos.age_str),
                    vph=CASE WHEN excluded.vph > 0 THEN excluded.vph ELSE videos.vph END,
                    outlier_mult=COALESCE(excluded.outlier_mult, videos.outlier_mult),
                    updated_at=excluded.updated_at
                """,
                (
                    v["id"],
                    v.get("channel") or channel_name,
                    v.get("title"),
                    v.get("views_num", 0),
                    v.get("views_str") or v.get("views", ""),
                    v.get("age_str") or v.get("age", ""),
                    v.get("vph", 0.0),
                    v.get("outlier_mult"),
                    v.get("url"),
                    ts,
                ),
            )


# ---------------------------------------------------------------------------
# Parsing & Scraping Helpers
# ---------------------------------------------------------------------------

def extract_yt_data(html):
    """Extracts ytInitialData JSON from YouTube HTML."""
    match = re.search(r"ytInitialData\s*=\s*({.+?});</script>", html)
    if match:
        try:
            return json.loads(match.group(1))
        except Exception:
            pass
    return None


def search_dict(partial, search_key):
    """Recursively yields values for a given dictionary key."""
    stack = [partial]
    while stack:
        cur = stack.pop(0)
        if isinstance(cur, dict):
            for k, v in cur.items():
                if k == search_key:
                    yield v
                else:
                    stack.append(v)
        elif isinstance(cur, list):
            stack.extend(cur)


def extract_video_id(url_or_id):
    """Extracts 11-character YouTube video ID from URL or returns bare ID."""
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([\w-]{11})", url_or_id)
    return m.group(1) if m else url_or_id.strip()


def parse_relative_time_to_hours(time_str):
    """Converts relative age text (e.g. '2 days ago', '3w ago', '9y ago') to approximate hours."""
    if not time_str:
        return 24.0
    s = time_str.lower().strip()
    m = re.search(
        r"(?:streamed\s+)?(\d+(?:\.\d+)?)\s*(seconds?|secs?|s|months?|mo|minutes?|mins?|m|hours?|hrs?|h|days?|d|weeks?|wks?|w|years?|yrs?|y)\b",
        s,
    )
    if not m:
        return 48.0
    num, unit = float(m.group(1)), m.group(2)
    unit_key = unit.rstrip("s") if len(unit) > 1 else unit
    scale = {
        "s": 1 / 3600.0, "sec": 1 / 3600.0, "second": 1 / 3600.0,
        "m": 1 / 60.0, "min": 1 / 60.0, "minute": 1 / 60.0,
        "h": 1.0, "hr": 1.0, "hour": 1.0,
        "d": 24.0, "day": 24.0,
        "w": 168.0, "wk": 168.0, "week": 168.0,
        "mo": 720.0, "month": 720.0,
        "y": 8760.0, "yr": 8760.0, "year": 8760.0,
    }
    mult = scale.get(unit_key)
    if mult is not None:
        return max(1.0 if mult >= 1.0 else 0.1, num * mult)
    return 48.0


def parse_views(views_str):
    """Parses view count text (e.g. '141K views', '1.3M') to integer."""
    if not views_str:
        return 0
    s = views_str.lower().replace("views", "").replace("view", "").strip()
    try:
        for suffix, mult in (("k", 1_000), ("m", 1_000_000), ("b", 1_000_000_000)):
            if suffix in s:
                return int(float(s.replace(suffix, "").strip()) * mult)
        return int(re.sub(r"[^\d]", "", s) or 0)
    except Exception:
        return 0


def parse_likes(likes_str):
    if not likes_str:
        return 0
    return parse_views(str(likes_str))


# ---------------------------------------------------------------------------
# Core Data Fetchers
# ---------------------------------------------------------------------------

def get_channel_info_and_videos(handle_or_url, limit=12):
    """Fetches channel metadata and recent uploads without an API key."""
    clean = handle_or_url.strip()
    url = clean.rstrip("/") if clean.startswith("http") else f"https://www.youtube.com/@{clean.lstrip('@')}"

    r = requests.get(url, headers=HEADERS, timeout=15)
    data = extract_yt_data(r.text)
    info = {"name": "Unknown", "subscribers": "N/A", "video_count": "N/A", "description": ""}

    if data:
        meta = data.get("metadata", {}).get("channelMetadataRenderer", {})
        info["name"] = meta.get("title", "Unknown")
        info["description"] = meta.get("description", "")
        for ph in search_dict(data, "pageHeaderRenderer"):
            for m in search_dict(ph, "contentMetadataViewModel"):
                for row in m.get("metadataRows", []):
                    for part in row.get("metadataParts", []):
                        t = part.get("text", {}).get("content", "")
                        if "subscriber" in t.lower():
                            info["subscribers"] = t
                        elif "video" in t.lower():
                            info["video_count"] = t
            break

    vr = requests.get(f"{url}/videos", headers=HEADERS, timeout=15)
    v_data = extract_yt_data(vr.text)
    videos = []

    if v_data:
        for item in search_dict(v_data, "lockupViewModel"):
            cmd = item.get("rendererContext", {}).get("commandContext", {}).get("onTap", {}).get("innertubeCommand", {})
            vid_id = cmd.get("watchEndpoint", {}).get("videoId")
            meta_item = item.get("metadata", {}).get("lockupMetadataViewModel", {})
            title = meta_item.get("title", {}).get("content")
            rows = meta_item.get("metadata", {}).get("contentMetadataViewModel", {}).get("metadataRows", [])
            stats = [p.get("text", {}).get("content") for row in rows for p in row.get("metadataParts", []) if p.get("text", {}).get("content")]
            if vid_id and title:
                raw_views = stats[0] if len(stats) > 0 else "0"
                raw_age = stats[1] if len(stats) > 1 else "recently"
                views_num = parse_views(raw_views)
                hours_age = parse_relative_time_to_hours(raw_age)
                videos.append({
                    "id": vid_id,
                    "title": title,
                    "views_str": raw_views,
                    "views_num": views_num,
                    "age_str": raw_age,
                    "hours_age": hours_age,
                    "vph": round(views_num / max(1.0, hours_age), 1),
                    "url": f"https://www.youtube.com/watch?v={vid_id}",
                })
                if len(videos) >= limit:
                    break

        if not videos:
            for vr_item in search_dict(v_data, "videoRenderer"):
                vid_id = vr_item.get("videoId")
                title = vr_item.get("title", {}).get("runs", [{}])[0].get("text")
                views_str = vr_item.get("viewCountText", {}).get("simpleText", "")
                age_str = vr_item.get("publishedTimeText", {}).get("simpleText", "")
                if vid_id and title:
                    views_num = parse_views(views_str)
                    hours_age = parse_relative_time_to_hours(age_str)
                    videos.append({
                        "id": vid_id,
                        "title": title,
                        "views_str": views_str,
                        "views_num": views_num,
                        "age_str": age_str,
                        "hours_age": hours_age,
                        "vph": round(views_num / max(1.0, hours_age), 1),
                        "url": f"https://www.youtube.com/watch?v={vid_id}",
                    })
                    if len(videos) >= limit:
                        break

    save_videos(videos, channel_name=info["name"])
    return info, videos


def search_youtube(query, limit=10):
    """Searches YouTube and returns structured search results."""
    r = requests.get("https://www.youtube.com/results", params={"search_query": query}, headers=HEADERS, timeout=15)
    data = extract_yt_data(r.text)
    if not data:
        return []
    results = []
    for vr in search_dict(data, "videoRenderer"):
        vid_id = vr.get("videoId")
        title = vr.get("title", {}).get("runs", [{}])[0].get("text")
        owner = vr.get("ownerText", {}).get("runs", [{}])[0].get("text", "Unknown")
        views_str = vr.get("viewCountText", {}).get("simpleText", "0 views")
        pub_str = vr.get("publishedTimeText", {}).get("simpleText", "")
        if vid_id and title:
            views_num = parse_views(views_str)
            hours_age = parse_relative_time_to_hours(pub_str)
            results.append({
                "id": vid_id,
                "channel": owner,
                "title": title,
                "views_str": views_str,
                "views_num": views_num,
                "age_str": pub_str,
                "vph": round(views_num / max(1.0, hours_age), 1),
                "url": f"https://www.youtube.com/watch?v={vid_id}",
            })
            if len(results) >= limit:
                break
    save_videos(results)
    return results


def get_autocomplete_suggestions(query):
    """Queries YouTube's live autocomplete endpoint."""
    r = requests.get(
        "http://suggestqueries.google.com/complete/search",
        params={"client": "youtube", "ds": "yt", "q": query},
        timeout=10,
    )
    start, end = r.text.find("(") + 1, r.text.rfind(")")
    if start > 0 and end > start:
        return [item[0] for item in json.loads(r.text[start:end])[1]]
    return []


def fetch_transcript_text(video_id_or_url, use_cache=True):
    """Fetches spoken transcript via youtube-transcript-api, cached in yt.db."""
    vid = extract_video_id(video_id_or_url)
    if use_cache:
        with get_db() as conn:
            row = conn.execute("SELECT text FROM transcripts WHERE video_id = ?", (vid,)).fetchone()
            if row and row["text"]:
                return vid, row["text"], None

    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        api = YouTubeTranscriptApi()
        transcript = api.fetch(vid)
        lines = [s.text.strip() for s in transcript.snippets if s.text.strip()]
        text = " ".join(lines)
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO transcripts (video_id, word_count, text, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(video_id) DO UPDATE SET word_count=excluded.word_count, text=excluded.text, updated_at=excluded.updated_at
                """,
                (vid, len(text.split()), text, now_iso()),
            )
        return vid, text, None
    except Exception as e:
        return vid, None, str(e)


def fetch_comments_innertube(video_id_or_url, limit=30):
    """Fetches top comments without an API key via YouTube Innertube continuation."""
    vid = extract_video_id(video_id_or_url)
    r = requests.get(f"https://www.youtube.com/watch?v={vid}", headers=HEADERS, timeout=15)
    data = extract_yt_data(r.text)
    key_match = re.search(r'"INNERTUBE_API_KEY":\s*"([^"]+)"', r.text)
    if not data or not key_match:
        return vid, []

    api_key = key_match.group(1)
    tokens = [t for t in re.findall(r'"token":\s*"([^"]+)"', json.dumps(data)) if len(t) > 80]

    comments = []
    for tok in tokens[:5]:
        res = requests.post(
            f"https://www.youtube.com/youtubei/v1/next?key={api_key}",
            json={"context": {"client": {"clientName": "WEB", "clientVersion": "2.20250101.00.00"}}, "continuation": tok},
            headers=HEADERS,
            timeout=15,
        ).json()

        # Modern 2025/2026 commentEntityPayload
        for c in search_dict(res, "commentEntityPayload"):
            props = c.get("properties", {})
            author = c.get("author", {}).get("displayName", "Unknown")
            text = props.get("content", {}).get("content", "").strip()
            likes = parse_likes(c.get("toolbar", {}).get("likeCountNotliked", "0"))
            if text:
                comments.append({"author": author, "likes": likes, "text": text})
                if len(comments) >= limit:
                    break

        # Legacy commentRenderer fallback
        if not comments:
            for c in search_dict(res, "commentRenderer"):
                author = c.get("authorText", {}).get("simpleText", "Unknown")
                text = "".join(run.get("text", "") for run in c.get("contentText", {}).get("runs", [])).strip()
                likes = parse_likes(c.get("voteCount", {}).get("simpleText", "0"))
                if text:
                    comments.append({"author": author, "likes": likes, "text": text})
                    if len(comments) >= limit:
                        break
        if comments:
            break

    if comments:
        ts = now_iso()
        with get_db() as conn:
            for c in comments:
                conn.execute(
                    "INSERT OR REPLACE INTO comments (video_id, author, likes, text, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (vid, c["author"], c["likes"], c["text"], ts),
                )
    return vid, comments


# ---------------------------------------------------------------------------
# CLI Commands
# ---------------------------------------------------------------------------

def cmd_channel(args):
    info, videos = get_channel_info_and_videos(args.target, limit=args.limit)
    if args.json:
        return print(json.dumps({"channel": info, "videos": videos}, indent=2, ensure_ascii=False))
    print(f"\nChannel: {info['name']} | {info['subscribers']} | {info['video_count']}")
    for i, v in enumerate(videos, 1):
        print(f"[{i:02d}] {v['title']}\n     {v['views_str']} | {v['age_str']} | ~{v['vph']} VPH | {v['url']}")


def cmd_outliers(args):
    info, videos = get_channel_info_and_videos(args.target, limit=args.limit)
    if not videos:
        if args.json:
            return print(json.dumps({"channel": info, "median_vph": 0, "videos": []}))
        return print("No videos found.")

    vphs = sorted(v["vph"] for v in videos)
    median_vph = vphs[len(vphs) // 2]
    for v in videos:
        v["outlier_mult"] = round(v["vph"] / max(0.1, median_vph), 1)
    save_videos(videos, channel_name=info["name"])

    if args.json:
        return print(json.dumps({"channel": info, "median_vph": median_vph, "videos": videos}, indent=2, ensure_ascii=False))

    print(f"\nChannel: {info['name']} | Median Baseline VPH: {median_vph} views/hr\n")
    print(f"{'#':<3} {'Outlier':<14} {'VPH':<9} {'Views':<12} {'Age':<14} {'Title'}")
    print("-" * 86)
    for i, v in enumerate(videos, 1):
        tag = f"OUTLIER ({v['outlier_mult']}x)" if v["outlier_mult"] >= 2.0 else "normal"
        print(f"{i:<3} {tag:<14} {v['vph']:<9} {v['views_str']:<12} {v['age_str']:<14} {v['title'][:45]}")


def cmd_search(args):
    results = search_youtube(args.query, limit=args.limit)
    if args.json:
        return print(json.dumps(results, indent=2, ensure_ascii=False))
    for i, r in enumerate(results, 1):
        print(f"[{i:02d}] [{r['channel']}] {r['title']}\n     {r['views_str']} | {r['age_str']} | ~{r['vph']} VPH | {r['url']}")


def cmd_suggest(args):
    suggestions = get_autocomplete_suggestions(args.query)
    if args.json:
        return print(json.dumps({"query": args.query, "suggestions": suggestions}, indent=2, ensure_ascii=False))
    for i, s in enumerate(suggestions, 1):
        print(f"  {i}. {s}")


def cmd_transcript(args):
    vid, text, err = fetch_transcript_text(args.target, use_cache=not args.no_cache)
    if not text:
        sys.exit(f"Failed to fetch transcript for {vid}: {err}")
    if args.output:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    if args.json:
        return print(json.dumps({"video_id": vid, "word_count": len(text.split()), "text": text}, indent=2, ensure_ascii=False))
    print(f"Transcript {vid} ({len(text.split())} words):")
    print(text if args.full else (text[:600] + ("..." if len(text) > 600 else "")))


def cmd_comments(args):
    vid, comments = fetch_comments_innertube(args.target, limit=args.limit)
    if args.json:
        return print(json.dumps({"video_id": vid, "comments": comments}, indent=2, ensure_ascii=False))
    print(f"\nTop {len(comments)} comments for {vid}:")
    for i, c in enumerate(comments, 1):
        print(f"[{i:02d}] ({c['likes']} likes) {c['author']}: {c['text'][:300]}")


def cmd_watch(args):
    vid = extract_video_id(args.target)
    out_dir = os.path.abspath(args.out or os.path.join(WATCH_DIR, vid))
    frames_dir = os.path.join(out_dir, "frames")
    sheets_dir = os.path.join(out_dir, "sheets")
    os.makedirs(frames_dir, exist_ok=True)
    os.makedirs(sheets_dir, exist_ok=True)

    mp4 = os.path.join(out_dir, "video.mp4")
    if not os.path.exists(mp4):
        res = subprocess.run(
            [
                sys.executable, "-m", "yt_dlp", "--no-warnings",
                "-f", "bv*[height<=480]+ba/b[height<=480]/b",
                "--merge-output-format", "mp4", "-o", mp4,
                f"https://www.youtube.com/watch?v={vid}",
            ],
            capture_output=True, text=True,
        )
        if not os.path.exists(mp4):
            sys.exit(f"Download failed:\n{res.stderr[-600:]}")

    for p in glob.glob(os.path.join(frames_dir, "*.jpg")) + glob.glob(os.path.join(sheets_dir, "*.jpg")):
        os.remove(p)

    subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"fps=1/{args.every},scale=480:-2", "-q:v", "4", os.path.join(frames_dir, "%04d.jpg")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-vf", f"fps=1/{args.every},scale=320:-2,tile=4x3:padding=4:margin=4", "-q:v", "4", os.path.join(sheets_dir, "sheet_%03d.jpg")], check=True)

    _, text, _ = fetch_transcript_text(vid)
    if text:
        with open(os.path.join(out_dir, "transcript.txt"), "w", encoding="utf-8") as f:
            f.write(text)

    sheets = sorted(glob.glob(os.path.join(sheets_dir, "*.jpg")))
    frames = sorted(glob.glob(os.path.join(frames_dir, "*.jpg")))
    payload = {"video_id": vid, "dir": out_dir, "frames": len(frames), "sheets": sheets, "has_transcript": bool(text)}
    if args.json:
        return print(json.dumps(payload, indent=2))
    print(f"Saved {len(frames)} frames & {len(sheets)} contact sheets (4x3) to {out_dir}")


def cmd_db(args):
    with get_db() as conn:
        if args.action == "stats":
            v_cnt = conn.execute("SELECT COUNT(*) FROM videos").fetchone()[0]
            t_cnt = conn.execute("SELECT COUNT(*) FROM transcripts").fetchone()[0]
            c_cnt = conn.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
            o_cnt = conn.execute("SELECT COUNT(*) FROM videos WHERE outlier_mult >= 2.0").fetchone()[0]
            data = {"db": DB_PATH, "videos": v_cnt, "outliers_2x": o_cnt, "transcripts": t_cnt, "comments": c_cnt}
            print(json.dumps(data, indent=2) if args.json else f"yt.db: {v_cnt} videos ({o_cnt} outliers >=2x) | {t_cnt} transcripts | {c_cnt} comments")
        elif args.action == "outliers":
            rows = [dict(r) for r in conn.execute("SELECT id, channel, title, vph, outlier_mult, url FROM videos WHERE outlier_mult >= 2.0 ORDER BY outlier_mult DESC LIMIT 25").fetchall()]
            if args.json:
                return print(json.dumps(rows, indent=2, ensure_ascii=False))
            for r in rows:
                print(f"[{r['outlier_mult']}x | {r['vph']} VPH] {r['channel']} — {r['title']} ({r['url']})")


def main():
    parser = argparse.ArgumentParser(description="Unified YouTube Research CLI (yt.py + yt.db)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_ch = sub.add_parser("channel", help="Fetch channel metadata and recent uploads")
    p_ch.add_argument("target")
    p_ch.add_argument("--limit", type=int, default=12)
    p_ch.add_argument("--json", action="store_true")
    p_ch.set_defaults(func=cmd_channel)

    p_out = sub.add_parser("outliers", help="Calculate VPH and flag >=2x outlier videos")
    p_out.add_argument("target")
    p_out.add_argument("--limit", type=int, default=15)
    p_out.add_argument("--json", action="store_true")
    p_out.set_defaults(func=cmd_outliers)

    p_sr = sub.add_parser("search", help="Search YouTube videos")
    p_sr.add_argument("query")
    p_sr.add_argument("--limit", type=int, default=10)
    p_sr.add_argument("--json", action="store_true")
    p_sr.set_defaults(func=cmd_search)

    p_sg = sub.add_parser("suggest", help="Live YouTube search autocomplete")
    p_sg.add_argument("query")
    p_sg.add_argument("--json", action="store_true")
    p_sg.set_defaults(func=cmd_suggest)

    p_tr = sub.add_parser("transcript", help="Fetch spoken transcript (cached in yt.db)")
    p_tr.add_argument("target")
    p_tr.add_argument("--output", "-o")
    p_tr.add_argument("--full", action="store_true")
    p_tr.add_argument("--no-cache", action="store_true")
    p_tr.add_argument("--json", action="store_true")
    p_tr.set_defaults(func=cmd_transcript)

    p_cm = sub.add_parser("comments", help="Fetch top comments (zero API key)")
    p_cm.add_argument("target")
    p_cm.add_argument("--limit", type=int, default=30)
    p_cm.add_argument("--json", action="store_true")
    p_cm.set_defaults(func=cmd_comments)

    p_wa = sub.add_parser("watch", help="Download <=480p video, extract frames + 4x3 contact sheets")
    p_wa.add_argument("target")
    p_wa.add_argument("--every", type=float, default=2.0)
    p_wa.add_argument("--out")
    p_wa.add_argument("--json", action="store_true")
    p_wa.set_defaults(func=cmd_watch)

    p_db = sub.add_parser("db", help="Inspect cached data in yt.db")
    p_db.add_argument("action", choices=["stats", "outliers"])
    p_db.add_argument("--json", action="store_true")
    p_db.set_defaults(func=cmd_db)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
