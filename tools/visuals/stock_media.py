#!/usr/bin/env python3
"""Zero-key reference photo & multi-image burst puller (Openverse + Wikimedia Commons)."""
import argparse
import io
import math
from pathlib import Path
import requests
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[2]
REFS_DIR = REPO_ROOT / "assets" / "refs"
HEADERS = {"User-Agent": "youtube-automation-editorial/1.0 (https://github.com/local/youtube-automation)"}


def search_openverse(query, limit=12, min_width=900):
    """Search Openverse CC/PD images and return landscape/clean candidate dicts."""
    r = requests.get(
        "https://api.openverse.org/v1/images/",
        params={"q": query, "page_size": min(20, max(limit * 2, 10)), "mature": "false"},
        headers=HEADERS,
        timeout=15,
    )
    if not r.ok:
        return []
    out = []
    for item in r.json().get("results", []):
        w = item.get("width") or 0
        h = item.get("height") or 0
        url = item.get("url") or ""
        ext = (item.get("filetype") or "").lower()
        if not url or ext in ("svg", "tiff") or w < min_width or h < 450:
            continue
        out.append({
            "source": "openverse",
            "title": (item.get("title") or "Untitled").strip()[:70],
            "url": url,
            "width": w,
            "height": h,
            "license": item.get("license", ""),
        })
        if len(out) >= limit:
            break
    return out


def search_wikimedia(query, limit=10, min_width=900):
    """Search Wikimedia Commons bitmap images with clean 1920px thumb URLs."""
    r = requests.get(
        "https://commons.wikimedia.org/w/api.php",
        params={
            "action": "query",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": query,
            "gsrlimit": min(25, limit * 2),
            "prop": "imageinfo",
            "iiprop": "url|size|mime",
            "iiurlwidth": "1920",
            "format": "json",
        },
        headers=HEADERS,
        timeout=15,
    )
    if not r.ok:
        return []
    pages = r.json().get("query", {}).get("pages", {})
    out = []
    for page in pages.values():
        info = (page.get("imageinfo") or [{}])[0]
        mime = info.get("mime", "")
        if not mime.startswith("image/") or "svg" in mime or "tiff" in mime:
            continue
        w = info.get("thumbwidth") or info.get("width") or 0
        h = info.get("thumbheight") or info.get("height") or 0
        url = info.get("thumburl") or info.get("url")
        if not url or w < min_width or h < 450:
            continue
        out.append({
            "source": "wikimedia",
            "title": page.get("title", "").replace("File:", "")[:70],
            "url": url,
            "width": w,
            "height": h,
            "license": "commons",
        })
        if len(out) >= limit:
            break
    return out


def download_image(url, out_path, max_side=1920):
    """Download an image URL, verify bitmap validity, and save cleanly as RGB JPEG/PNG."""
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    im = Image.open(io.BytesIO(r.content)).convert("RGB")
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, quality=92)
    return im.size


def make_sheet(paths, out_path):
    """Create a labeled contact sheet from downloaded image files."""
    if not paths:
        return
    cols = min(3, len(paths))
    rows = math.ceil(len(paths) / cols)
    tw, th = 640, 360
    sheet = Image.new("RGB", (cols * tw, rows * th), (20, 20, 22))
    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGB")
        im.thumbnail((tw - 16, th - 48), Image.Resampling.LANCZOS)
        x, y = (idx % cols) * tw, (idx // cols) * th
        ox = x + (tw - im.width) // 2
        oy = y + 36 + (th - 40 - im.height) // 2
        sheet.paste(im, (ox, oy))
        draw.text((x + 12, y + 10), f"{idx + 1}. {p.name}", fill=(250, 249, 240))
    sheet.save(out_path)


def main():
    ap = argparse.ArgumentParser(description="Search & download real reference images or multi-image bursts.")
    ap.add_argument("query", help="Search keywords")
    ap.add_argument("--source", choices=["auto", "openverse", "wikimedia"], default="auto")
    ap.add_argument("--pick", type=str, help="Comma-separated 1-based candidate indices to download (e.g. '1' or '1,3,4')")
    ap.add_argument("--burst", type=int, default=0, help="Auto-pick first N distinct images for a rapid burst")
    ap.add_argument("--slug", default="ref", help="Output filename stem under assets/refs/")
    ap.add_argument("--out-dir", default=str(REFS_DIR), help="Directory to save into (default: global assets/refs/)")
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()

    candidates = []
    if args.source in ("auto", "openverse"):
        candidates.extend(search_openverse(args.query, limit=args.limit))
    if args.source in ("wikimedia",) or (args.source == "auto" and len(candidates) < 4):
        candidates.extend(search_wikimedia(args.query, limit=args.limit))

    if not candidates:
        raise SystemExit(f"No clean high-res images found for '{args.query}'")

    for idx, c in enumerate(candidates, 1):
        print(f"[{idx:02d}] ({c['source']}, {c['width']}x{c['height']}) {c['title']}\n     {c['url']}")

    indices = []
    if args.pick:
        indices = [int(x.strip()) for x in args.pick.split(",") if x.strip()]
    elif args.burst > 0:
        indices = list(range(1, min(args.burst, len(candidates)) + 1))

    if not indices:
        return

    out_dir = Path(args.out_dir)
    saved = []
    for k, idx in enumerate(indices, 1):
        if idx < 1 or idx > len(candidates):
            print(f"Skipping invalid index {idx}")
            continue
        c = candidates[idx - 1]
        fname = f"{args.slug}.jpg" if len(indices) == 1 else f"{args.slug}_{k:02d}.jpg"
        dest = out_dir / fname
        try:
            w, h = download_image(c["url"], dest)
            print(f"Saved {w}x{h} -> {dest}")
            saved.append(dest)
        except Exception as exc:
            print(f"Failed index {idx} ({c['url']}): {exc}")

    if len(saved) > 1:
        sheet_path = out_dir / f"{args.slug}_sheet.png"
        make_sheet(saved, sheet_path)
        print(f"Saved preview sheet -> {sheet_path}")


if __name__ == "__main__":
    main()
