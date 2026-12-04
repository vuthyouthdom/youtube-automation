#!/usr/bin/env python3
"""Global Scene & Prop Library CLI: list, search, compose, and build-catalog."""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw
from render_scene import REPO_ROOT, LIB_DIR, PROPS_DIR, render_svgs

SCENES_DIR = LIB_DIR / "scenes"
REQUIRED_PRESET_KEYS = {"scene_type", "style", "description", "layers"}


def iter_variants():
    if not SCENES_DIR.exists():
        return []
    out = []
    for type_dir in sorted(SCENES_DIR.iterdir()):
        if not type_dir.is_dir():
            continue
        for style_dir in sorted(type_dir.iterdir()):
            preset_path = style_dir / "preset.json"
            if style_dir.is_dir() and preset_path.exists():
                data = json.loads(preset_path.read_text(encoding="utf8"))
                missing = REQUIRED_PRESET_KEYS - set(data.keys())
                if missing:
                    raise SystemExit(f"Invalid preset {preset_path}: missing {sorted(missing)}")
                out.append((type_dir.name, style_dir.name, style_dir, data))
    return out


def iter_props():
    if not PROPS_DIR.exists():
        return []
    return [
        f"{p.parent.name}/{p.stem}"
        for p in sorted(PROPS_DIR.glob("*/*.svg"))
    ]


def cmd_list(args):
    variants = iter_variants()
    props = iter_props()
    print(f"Scene Variants ({len(variants)}):")
    for tdir, sdir, _, data in variants:
        if args.type and data["scene_type"] != args.type:
            continue
        print(f"  - {data['scene_type']}/{data['style']}: {data['description']}")
    if not args.type:
        print(f"\nReusable Props ({len(props)}): {', '.join(props)}")


def cmd_search(args):
    q = args.query.lower()
    variants = iter_variants()
    props = iter_props()
    print(f"Matches for '{args.query}':")
    for _, _, _, data in variants:
        blob = json.dumps(data).lower()
        if q in blob:
            print(f"  [scene] {data['scene_type']}/{data['style']} -> {data['description']}")
    for pr in props:
        if q in pr.lower():
            print(f"  [prop]  {pr}")


def cmd_compose(args):
    variants = iter_variants()
    match = None
    for _, _, sdir, data in variants:
        if f"{data['scene_type']}/{data['style']}" == args.variant or data["style"] == args.variant:
            match = (sdir, data)
            break
    if not match:
        raise SystemExit(f"Variant not found: {args.variant}")
    sdir, data = match
    tpl = sdir / "template.svg"
    if not tpl.exists():
        raise SystemExit(f"Variant {args.variant} has no template.svg")

    svg_text = tpl.read_text(encoding="utf8")
    if args.replace:
        for pair in args.replace:
            k, v = pair.split("=", 1)
            svg_text = svg_text.replace(f"{{{{{k}}}}}", v)

    tmp_svg = Path(args.out).with_suffix(".svg")
    tmp_svg.parent.mkdir(parents=True, exist_ok=True)
    tmp_svg.write_text(svg_text, encoding="utf8")
    render_svgs([str(tmp_svg)], out_file=args.out, theme=args.theme)
    print(f"Composed {data['scene_type']}/{data['style']} -> {args.out}")


def cmd_build_catalog(args):
    variants = iter_variants()
    props = iter_props()

    svg_jobs = []
    for _, _, sdir, data in variants:
        tpl = sdir / "template.svg"
        prev = sdir / "preview.png"
        if tpl.exists():
            svg_jobs.append((tpl, prev))

    if svg_jobs and not args.skip_render:
        render_svgs(
            [str(t) for t, _ in svg_jobs],
            width=960,
            height=540,
            scale=1,
            theme=args.theme,
            bg_fill="#FAF9F0",
        )
        # Rename <dir>/template.png -> <dir>/preview.png
        for tpl, prev in svg_jobs:
            rendered = tpl.with_name("template.png")
            if rendered.exists():
                rendered.replace(prev)

    bridges_path = SCENES_DIR / "_bridges.json"
    bridges_data = json.loads(bridges_path.read_text(encoding="utf8")) if bridges_path.exists() else {}

    catalog = {
        "scene_count": len(variants),
        "prop_count": len(props),
        "props": props,
        "bridges_ref": "library/scenes/_bridges.json",
        "easings": list(bridges_data.get("easings", {}).keys()),
        "bridges": list(bridges_data.get("bridges", {}).keys()),
        "scenes": [
            {
                "scene_type": data["scene_type"],
                "style": data["style"],
                "folder": f"library/scenes/{tdir}/{sdir_name}",
                "description": data["description"],
                "easing": data.get("easing", "cubic_ease_out"),
                "bridge": data.get("bridge", ""),
                "has_template_svg": (sdir / "template.svg").exists(),
                "has_preview": (sdir / "preview.png").exists(),
                "source_refs": data.get("source_refs", []),
                "layers": data.get("layers", []),
            }
            for tdir, sdir_name, sdir, data in variants
        ],
    }
    (LIB_DIR / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf8")

    previews = [(data["scene_type"], data["style"], sdir / "preview.png") for _, _, sdir, data in variants if (sdir / "preview.png").exists()]
    if previews:
        cols, tw, th = 4, 480, 270
        rows = math.ceil(len(previews) / cols)
        sheet = Image.new("RGB", (cols * tw, rows * th), (24, 24, 27))
        draw = ImageDraw.Draw(sheet)
        for idx, (stype, sstyle, ppath) in enumerate(previews):
            im = Image.open(ppath).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            x, y = (idx % cols) * tw, (idx // cols) * th
            sheet.paste(im, (x, y))
            label = f"{stype}/{sstyle}"
            draw.rectangle([x + 6, y + 6, x + min(tw - 12, 18 + len(label) * 7), y + 28], fill=(17, 17, 17))
            draw.text((x + 12, y + 11), label, fill=(250, 249, 240))
        sheet_path = LIB_DIR / "_catalog_sheet.png"
        sheet.save(sheet_path)
        print(f"Built catalog ({len(variants)} variants, {len(props)} props) -> {sheet_path}")


def main():
    ap = argparse.ArgumentParser(description="Global Scene & Prop Library CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list")
    p_list.add_argument("--type", help="Filter by scene_type")

    p_search = sub.add_parser("search")
    p_search.add_argument("query")

    p_comp = sub.add_parser("compose")
    p_comp.add_argument("variant", help="<scene_type>/<style> or <style>")
    p_comp.add_argument("--out", required=True)
    p_comp.add_argument("--theme", default="stick_cream")
    p_comp.add_argument("--replace", action="append", help="Placeholder token key=value")

    p_cat = sub.add_parser("build-catalog")
    p_cat.add_argument("--theme", default="stick_cream")
    p_cat.add_argument("--skip-render", action="store_true")

    args = ap.parse_args()
    {"list": cmd_list, "search": cmd_search, "compose": cmd_compose, "build-catalog": cmd_build_catalog}[args.cmd](args)


if __name__ == "__main__":
    main()
