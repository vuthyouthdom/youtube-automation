#!/usr/bin/env python3
"""Verify visuals/manifest.json completeness (supports comma-separated multi-layer files) and build _contact_sheet.png."""
import argparse, json, math, os
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[2]


def resolve_asset(base_dir, entry_name):
    name = entry_name.strip()
    if not name:
        return None
    candidates = [
        Path(base_dir) / os.path.basename(name),
        Path(base_dir) / name,
        REPO_ROOT / "assets" / "memes" / os.path.basename(name),
        REPO_ROOT / "assets" / "refs" / os.path.basename(name),
        REPO_ROOT / "assets" / "clips" / os.path.basename(name),
        REPO_ROOT / name,
    ]
    # Also allow channel assets/<category>/<name>
    parts = Path(base_dir).resolve().parts
    if "channels" in parts:
        idx = parts.index("channels")
        if idx + 1 < len(parts):
            ch_assets = Path(*parts[: idx + 2]) / "assets"
            candidates.extend([
                ch_assets / "memes" / os.path.basename(name),
                ch_assets / "character" / os.path.basename(name),
            ])
    for c in candidates:
        if c.exists() and c.is_file():
            return str(c)
    # Fallback recursive search inside channel/global memes folders
    target_name = os.path.basename(name)
    meme_roots = [
        REPO_ROOT / "assets" / "memes",
        REPO_ROOT / "assets" / "refs",
        REPO_ROOT / "assets" / "clips",
    ]
    if "channels" in parts:
        idx = parts.index("channels")
        if idx + 1 < len(parts):
            meme_roots.insert(0, Path(*parts[: idx + 2]) / "assets" / "memes")
    for root in meme_roots:
        if root.exists():
            for match in root.rglob(target_name):
                if match.is_file():
                    return str(match)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="manifest.json")
    ap.add_argument("--out", default="_contact_sheet.png")
    ap.add_argument("--batch", type=int, default=None, help="Optional batch number to filter check")
    args = ap.parse_args()

    base = os.path.dirname(os.path.abspath(args.manifest))
    items = json.load(open(args.manifest, encoding="utf8"))
    if args.batch is not None:
        items = [it for it in items if it.get("batch") == args.batch]

    missing, imgs = [], []

    for it in items:
        if it.get("source_type") in ("motion_card", "TBD"):
            if it.get("source_type") == "TBD":
                missing.append(f"{it['scene_id']} (TBD): {it['cue']}")
            continue
        raw_f = it.get("file", "")
        entries = [x.strip() for x in raw_f.split(",") if x.strip()]
        if not entries:
            missing.append(f"{it['scene_id']} ({it['source_type']}): {it['cue']}")
            continue
        first_img = None
        for entry in entries:
            resolved = resolve_asset(base, entry)
            if not resolved:
                missing.append(f"{it['scene_id']} missing '{entry}': {it['cue']}")
            elif first_img is None and resolved.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                first_img = resolved
        if first_img:
            imgs.append((it["scene_id"], first_img))

    print(f"Total checked scenes: {len(items)} | Preview images: {len(imgs)} | Missing: {len(missing)}")
    for m in missing:
        print(f"  ! MISSING: {m}")

    if imgs:
        cols, tw, th = 4, 480, 270
        rows = math.ceil(len(imgs) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * th), (24, 24, 27))
        draw = ImageDraw.Draw(sheet)
        for idx, (sid, path) in enumerate(imgs):
            im = Image.open(path).convert("RGBA")
            bg = Image.new("RGBA", im.size, (250, 249, 240, 255))
            bg.alpha_composite(im)
            thumb = bg.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x, y = (idx % cols) * tw, (idx // cols) * th
            sheet.paste(thumb, (x, y))
            draw.rectangle([x + 6, y + 6, x + 76, y + 30], fill=(0, 0, 0))
            draw.text((x + 12, y + 12), f"S{sid}", fill=(255, 255, 255))
        sheet.save(os.path.join(base, args.out))
        print(f"Saved contact sheet -> {os.path.join(base, args.out)}")


if __name__ == "__main__":
    main()
