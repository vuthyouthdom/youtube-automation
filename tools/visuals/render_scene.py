#!/usr/bin/env python3
"""Render custom full-stage scene SVGs (default 960x540 viewBox -> 1920x1080 transparent PNG).
Supports --theme tokens ({{ink}}, {{bg}}, {{purple}}, {{accent}}, {{glow}}, {{muted}})
and {{prop:category/name@x,y,scale}} inclusions from library/props/.
"""
import argparse
import glob
import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_DIR = REPO_ROOT / "library"
PROPS_DIR = LIB_DIR / "props"
THEMES_DIR = LIB_DIR / "themes"

DEFAULT_THEME = {
    "bg": "#FAF9F0",
    "ink": "#111111",
    "purple": "#5B4B8A",
    "accent": "#EF4444",
    "glow": "#F59E0B",
    "muted": "#9CA3AF",
}


def load_theme(theme_arg):
    if not theme_arg:
        return dict(DEFAULT_THEME)
    p = Path(theme_arg)
    if not p.exists():
        p = THEMES_DIR / f"{theme_arg}.json"
    if not p.exists():
        raise SystemExit(f"Theme not found: {theme_arg}")
    data = json.loads(p.read_text(encoding="utf8"))
    merged = dict(DEFAULT_THEME)
    merged.update(data)
    return merged


def expand_props(svg_text):
    """Replace {{prop:cat/name@x,y,scale}} with inner SVG group translated & scaled."""
    pattern = re.compile(r"\{\{prop:([a-zA-Z0-9_/-]+)(?:@([^}]+))?\}\}")

    def repl(m):
        prop_rel = m.group(1).strip()
        coords = m.group(2) or "0,0,1"
        parts = [c.strip() for c in coords.split(",")]
        x = float(parts[0]) if len(parts) > 0 and parts[0] else 0.0
        y = float(parts[1]) if len(parts) > 1 and parts[1] else 0.0
        s = float(parts[2]) if len(parts) > 2 and parts[2] else 1.0
        prop_file = PROPS_DIR / f"{prop_rel}.svg"
        if not prop_file.exists():
            raise SystemExit(f"Prop not found: {prop_file}")
        raw = prop_file.read_text(encoding="utf8")
        # Strip outer <svg ...> and </svg> so the prop embeds cleanly inside parent SVG
        inner = re.sub(r"^\s*<svg[^>]*>", "", raw, count=1, flags=re.I | re.S)
        inner = re.sub(r"</svg>\s*$", "", inner, count=1, flags=re.I | re.S)
        return f'<g transform="translate({x:g} {y:g}) scale({s:g})">{inner}</g>'

    return pattern.sub(repl, svg_text)


def apply_theme(svg_text, theme):
    out = svg_text
    for k, v in theme.items():
        if isinstance(v, str):
            out = out.replace(f"{{{{{k}}}}}", v)
    return out


def compile_svg(svg_text, theme=None):
    t = theme if isinstance(theme, dict) else load_theme(theme)
    return apply_theme(expand_props(svg_text), t)


def render_svgs(svg_paths, out_dir=None, out_file=None, width=960, height=540, scale=2, theme=None, bg_fill=None):
    if out_file and len(svg_paths) != 1:
        raise SystemExit("--out can only be used with a single --svg input")

    theme_dict = load_theme(theme)
    items = []
    for p in svg_paths:
        src = Path(p)
        if not src.exists():
            raise SystemExit(f"SVG not found: {src}")
        dst = Path(out_file) if out_file else (Path(out_dir or src.parent) / f"{src.stem}.png")
        dst.parent.mkdir(parents=True, exist_ok=True)
        compiled = compile_svg(src.read_text(encoding="utf8"), theme_dict)
        items.append((compiled, dst))

    body_bg = bg_fill if bg_fill else "transparent"
    omit_bg = bg_fill is None

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        for svg_text, dst in items:
            html = (
                f"<!DOCTYPE html><html><body style='margin:0;background:{body_bg};"
                f"width:{width}px;height:{height}px;overflow:hidden;'>{svg_text}</body></html>"
            )
            page.set_content(html)
            page.screenshot(path=str(dst), omit_background=omit_bg)
            print(f"Rendered {dst} ({width*scale}x{height*scale})")
        browser.close()


def main():
    ap = argparse.ArgumentParser(description="Render full-stage scene SVGs to 1920x1080 transparent PNGs")
    ap.add_argument("--svg", action="append", help="Path or glob to .svg file(s); repeatable")
    ap.add_argument("--out-dir", help="Output directory for batch rendering (defaults to each SVG's folder)")
    ap.add_argument("--out", help="Exact output PNG path for a single --svg")
    ap.add_argument("--theme", default="stick_cream", help="Theme name in library/themes/ or JSON path")
    ap.add_argument("--bg-fill", default=None, help="Optional solid background hex (omit for transparent PNG)")
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=540)
    ap.add_argument("--scale", type=int, default=2)
    args = ap.parse_args()

    if not args.svg:
        raise SystemExit("Provide at least one --svg path or glob")

    paths = []
    for pattern in args.svg:
        matched = sorted(glob.glob(pattern))
        paths.extend(matched if matched else [pattern])

    render_svgs(
        paths,
        out_dir=args.out_dir,
        out_file=args.out,
        width=args.width,
        height=args.height,
        scale=args.scale,
        theme=args.theme,
        bg_fill=args.bg_fill,
    )


if __name__ == "__main__":
    main()
