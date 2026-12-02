#!/usr/bin/env python3
"""Verify visuals/manifest.json completeness and build _contact_sheet.png for human review."""
import argparse, json, math, os
from PIL import Image, ImageDraw

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default="manifest.json")
    ap.add_argument("--out", default="_contact_sheet.png")
    args = ap.parse_args()

    base = os.path.dirname(os.path.abspath(args.manifest))
    items = json.load(open(args.manifest, encoding="utf8"))
    missing, imgs = [], []

    for it in items:
        if it["source_type"] == "motion_card":
            continue
        f = it.get("file", "")
        p = os.path.join(base, os.path.basename(f)) if f else ""
        if not f or not os.path.exists(p):
            missing.append(f"{it['scene_id']} ({it['source_type']}): {it['cue']}")
        elif p.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            imgs.append((it["scene_id"], p))

    print(f"Total scenes: {len(items)} | Checked images: {len(imgs)} | Missing: {len(missing)}")
    for m in missing:
        print(f"  ! MISSING: {m}")

    if imgs:
        cols, tw, th = 4, 480, 270
        rows = math.ceil(len(imgs) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * th), (24, 24, 27))
        draw = ImageDraw.Draw(sheet)
        for idx, (sid, path) in enumerate(imgs):
            im = Image.open(path).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x, y = (idx % cols) * tw, (idx // cols) * th
            sheet.paste(im, (x, y))
            draw.rectangle([x + 6, y + 6, x + 64, y + 30], fill=(0, 0, 0))
            draw.text((x + 12, y + 12), f"S{sid}", fill=(255, 255, 255))
        sheet.save(os.path.join(base, args.out))
        print(f"Saved contact sheet -> {os.path.join(base, args.out)}")

if __name__ == "__main__":
    main()
