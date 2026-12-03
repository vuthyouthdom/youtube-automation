#!/usr/bin/env python3
"""Render transparent 1920x1080 shot PNGs (or textured V1 canvas) using HTML/CSS + Playwright."""
import argparse
import base64
import html
import json
import os
import re
import numpy as np
import requests
from PIL import Image
from playwright.sync_api import sync_playwright

W, H = 1920, 1080

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1920px; height: 1080px;
  background: transparent;
  display: flex; align-items: center; justify-content: center;
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Helvetica Neue", Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
"""


def render_batch_html_to_pngs(items):
    """Render list of (body_html, extra_css, out_path) using a single Chromium instance."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for body_html, extra_css, out_path in items:
            doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{BASE_CSS}\n{extra_css}</style></head><body>{body_html}</body></html>"
            page.set_content(doc)
            page.screenshot(path=out_path, omit_background=True)
        browser.close()


def render_textured_canvas(color_hex, out_path, grain=True, grid=False):
    h = color_hex.lstrip("#")
    rgb = np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], dtype=np.float32)
    arr = np.broadcast_to(rgb, (H, W, 3)).copy()
    if grain:
        rng = np.random.default_rng(42)
        noise = rng.normal(0.0, 4.5, (H, W, 1)).astype(np.float32)
        arr = np.clip(arr + noise, 0, 255)
    if grid:
        arr[::48, :, :] = np.clip(arr[::48, :, :] + 14, 0, 255)
        arr[:, ::48, :] = np.clip(arr[:, ::48, :] + 14, 0, 255)
    Image.fromarray(arr.astype(np.uint8), "RGB").save(out_path)


def fetch_book_cover_b64(query):
    """Search Open Library for a real book cover and return base64 data URI."""
    r = requests.get("https://openlibrary.org/search.json", params={"q": query, "limit": 5}, timeout=12)
    docs = r.json().get("docs", [])
    for doc in docs:
        cover_id = doc.get("cover_i")
        if cover_id:
            img_r = requests.get(f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg", timeout=15)
            if img_r.ok and len(img_r.content) > 5000:
                b64 = base64.b64encode(img_r.content).decode("ascii")
                return f"data:image/jpeg;base64,{b64}"
    raise RuntimeError(f"No book cover found for query: {query}")


def format_inline_accents(text, accent_color):
    parts = re.split(r"(\*[^*]+\*)", text)
    out = []
    for p in parts:
        if p.startswith("*") and p.endswith("*") and len(p) > 2:
            out.append(f'<span style="color:{accent_color}">{html.escape(p[1:-1])}</span>')
        else:
            out.append(html.escape(p))
    return "".join(out)


def build_text_punch(spec):
    lines = spec.get("lines", [])
    size = spec.get("size", 84)
    accent = spec.get("accent_color", "#EF4444")
    align = spec.get("align", "center")
    handwritten = spec.get("handwritten", False)
    font_family = '"Marker Felt", "Chalkboard SE", "Comic Sans MS", sans-serif' if handwritten else 'inherit'
    weight = 500 if handwritten else 800
    tracking = '0.02em' if handwritten else '-0.03em'
    css = f"""
    .wrap {{ text-align: {align}; display: flex; flex-direction: column; gap: 18px; align-items: {"flex-start" if align == "left" else "center"}; max-width: 1560px; font-family: {font_family}; }}
    .line {{ font-size: {size}px; font-weight: {weight}; letter-spacing: {tracking}; line-height: 1.15; }}
    .strike {{ position: relative; display: inline-block; }}
    .strike::after {{
      content: ""; position: absolute; left: -16px; right: -16px; top: 52%;
      height: 10px; background: #EF4444; transform: rotate(-1.5deg); border-radius: 6px;
    }}
    """
    html_lines = []
    for item in lines:
        if isinstance(item, str):
            text, color, strike = item, "#111111", False
        else:
            text = item.get("text", "")
            color = item.get("color", "#111111")
            strike = item.get("strike", False)
        cls = "line strike" if strike else "line"
        inner = format_inline_accents(text, accent)
        html_lines.append(f'<div class="{cls}" style="color:{color}">{inner}</div>')
    return f'<div class="wrap">{"".join(html_lines)}</div>', css


def build_meme_caption(spec):
    text = spec.get("text", "")
    size = spec.get("size", 58)
    accent = spec.get("accent_color", "#EF4444")
    color = spec.get("color", "#5B4B8A")
    handwritten = spec.get("handwritten", True)
    font_family = '"Marker Felt", "Chalkboard SE", "Comic Sans MS", sans-serif' if handwritten else 'inherit'
    weight = 500 if handwritten else 800
    css = f"""
    body {{ align-items: flex-end; padding-bottom: 68px; }}
    .cap {{ font-family: {font_family}; font-size: {size}px; font-weight: {weight}; letter-spacing: 0.02em; color: {color}; text-align: center; }}
    """
    return f'<div class="cap">{format_inline_accents(text, accent)}</div>', css


def build_red_x(spec):
    size = int(spec.get("size", 680))
    color = spec.get("color", "#EF4444")
    svg = (
        f'<svg width="{size}" height="{size}" viewBox="0 0 200 200" fill="none">'
        f'<path d="M26 28 L174 172" stroke="{color}" stroke-width="20" stroke-linecap="round"/>'
        f'<path d="M174 26 L28 174" stroke="{color}" stroke-width="20" stroke-linecap="round"/>'
        f'</svg>'
    )
    return svg, ""


def build_notion_checklist(spec):
    title = html.escape(spec.get("title", "Checklist"))
    rows = spec.get("rows", [])
    visible_count = spec.get("visible_count", len(rows))
    css = """
    .card {
      width: 980px; background: #191919; border-radius: 24px; padding: 48px 56px;
      box-shadow: 0 32px 70px rgba(0,0,0,0.38), 0 0 0 1px rgba(255,255,255,0.08);
      color: #EDEDED;
    }
    .hdr { font-size: 44px; font-weight: 700; letter-spacing: -0.02em; padding-bottom: 24px; border-bottom: 1px solid #2E2E2E; margin-bottom: 28px; display: flex; align-items: center; gap: 16px; }
    .dot { width: 14px; height: 14px; border-radius: 50%; background: #3B82F6; }
    .rows { display: flex; flex-direction: column; gap: 22px; }
    .row { display: flex; align-items: center; gap: 22px; font-size: 36px; font-weight: 500; padding: 14px 18px; border-radius: 14px; background: #222222; }
    .row.fail { background: rgba(239, 68, 68, 0.14); color: #FCA5A5; border: 1px solid rgba(239, 68, 68, 0.35); }
    .row.dim { opacity: 0.12; }
    .box { width: 42px; height: 42px; border-radius: 10px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
    .box.ok { background: #2563EB; }
    .box.fail { background: #EF4444; }
    """
    check_svg = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
    x_svg = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>'
    row_html = []
    for idx, r in enumerate(rows):
        ok = r.get("ok", True)
        cls = "row" if ok else "row fail"
        if idx >= visible_count:
            cls += " dim"
        bcls = "box ok" if ok else "box fail"
        icon = check_svg if ok else x_svg
        row_html.append(f'<div class="{cls}"><div class="{bcls}">{icon}</div><div>{html.escape(r.get("text",""))}</div></div>')
    return f'<div class="card"><div class="hdr"><div class="dot"></div><div>{title}</div></div><div class="rows">{"".join(row_html)}</div></div>', css


def build_youtube_player(spec):
    title = html.escape(spec.get("title", "Video Title"))
    meta = html.escape(spec.get("meta", "2:14 AM • 1.8M views"))
    progress = int(spec.get("progress", 68))
    css = f"""
    .yt {{
      width: 1080px; background: #0F0F0F; border-radius: 26px; padding: 28px;
      box-shadow: 0 36px 80px rgba(0,0,0,0.42), 0 0 0 1px rgba(255,255,255,0.08);
      color: #FFFFFF;
    }}
    .screen {{
      width: 100%; height: 520px; border-radius: 16px; position: relative; overflow: hidden;
      background: radial-gradient(circle at 50% 45%, #27272A 0%, #141417 100%);
      display: flex; align-items: center; justify-content: center;
    }}
    .play {{
      width: 112px; height: 78px; background: rgba(239, 68, 68, 0.94); border-radius: 20px;
      display: flex; align-items: center; justify-content: center;
      box-shadow: 0 12px 30px rgba(0,0,0,0.45);
    }}
    .bar-bg {{ position: absolute; left: 0; right: 0; bottom: 0; height: 8px; background: rgba(255,255,255,0.2); }}
    .bar-fg {{ width: {progress}%; height: 100%; background: #EF4444; }}
    .info {{ padding: 24px 6px 8px 6px; }}
    .title {{ font-size: 38px; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 10px; }}
    .meta {{ font-size: 26px; color: #A1A1AA; font-weight: 500; }}
    """
    play_svg = '<svg width="40" height="40" viewBox="0 0 24 24" fill="white"><polygon points="6,4 20,12 6,20"/></svg>'
    return f'<div class="yt"><div class="screen"><div class="play">{play_svg}</div><div class="bar-bg"><div class="bar-fg"></div></div></div><div class="info"><div class="title">{title}</div><div class="meta">{meta}</div></div></div>', css


def build_book_cover(spec):
    query = spec.get("query", "The Way of the Superior Man David Deida")
    badge = spec.get("badge", "")
    title_overlay = spec.get("title_overlay", "")
    data_uri = fetch_book_cover_b64(query)
    css = """
    .book-wrap { position: relative; display: flex; flex-direction: column; align-items: center; gap: 28px; }
    .cover {
      height: 620px; width: auto; border-radius: 10px 18px 18px 10px;
      box-shadow: -10px 24px 55px rgba(0,0,0,0.42), 0 0 0 1px rgba(0,0,0,0.12);
      transform: perspective(1200px) rotateY(-8deg);
    }
    .badge {
      background: #111111; color: #FAF9F0; font-size: 36px; font-weight: 800;
      padding: 14px 36px; border-radius: 999px; letter-spacing: 0.04em;
      box-shadow: 0 14px 30px rgba(0,0,0,0.22);
    }
    .title-overlay {
      font-family: "Marker Felt", "Chalkboard SE", "Comic Sans MS", sans-serif;
      font-size: 48px; font-weight: 500; color: #111111; letter-spacing: 0.02em;
      text-align: center; text-shadow: 0 2px 0 rgba(250,249,240,0.9);
    }
    """
    badge_html = f'<div class="badge">{html.escape(badge)}</div>' if badge else ""
    overlay_html = f'<div class="title-overlay">{html.escape(title_overlay)}</div>' if title_overlay else ""
    return f'<div class="book-wrap"><img class="cover" src="{data_uri}"/>{overlay_html}{badge_html}</div>', css


def build_split_arrow(spec):
    left = html.escape(spec.get("left", "Comfort"))
    right = html.escape(spec.get("right", "Decay"))
    left_sub = html.escape(spec.get("left_sub", ""))
    right_sub = html.escape(spec.get("right_sub", ""))
    right_color = spec.get("right_color", "#EF4444")
    css = f"""
    .split {{ display: flex; align-items: center; gap: 64px; }}
    .box {{
      width: 480px; min-height: 260px; background: #FFFFFF; border-radius: 24px; padding: 42px;
      box-shadow: 0 26px 60px rgba(0,0,0,0.18), 0 0 0 3px #111111;
      display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; gap: 12px;
    }}
    .lbl {{ font-size: 54px; font-weight: 800; letter-spacing: -0.02em; color: #111111; }}
    .lbl.right {{ color: {right_color}; }}
    .sub {{ font-size: 28px; font-weight: 500; color: #52525B; }}
    """
    arrow_svg = '<svg width="160" height="80" viewBox="0 0 160 80" fill="none"><path d="M10 48 Q80 12 142 44" stroke="#111111" stroke-width="8" stroke-linecap="round"/><polyline points="122,26 146,45 118,58" stroke="#111111" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    ls = f'<div class="sub">{left_sub}</div>' if left_sub else ""
    rs = f'<div class="sub">{right_sub}</div>' if right_sub else ""
    return f'<div class="split"><div class="box"><div class="lbl">{left}</div>{ls}</div>{arrow_svg}<div class="box"><div class="lbl right">{right}</div>{rs}</div></div>', css


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True, choices=[
        "canvas", "text_punch", "additive_text", "stat_counter",
        "meme_caption", "red_x", "notion_checklist", "youtube_player",
        "book_cover", "split_arrow"
    ])
    ap.add_argument("--spec", default="{}")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    spec = json.loads(args.spec)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    if args.type == "canvas":
        color = spec.get("color", "#FAF9F0")
        render_textured_canvas(color, args.out, grain=spec.get("grain", True), grid=spec.get("grid", False))
        print(f"Saved textured canvas ({color}) -> {args.out}")
        return

    if args.type == "additive_text":
        steps = spec.get("steps", [])
        size = spec.get("size", 116)
        accent = spec.get("accent_color", "#EF4444")
        stem, ext = os.path.splitext(args.out)
        batch = []
        for idx, step in enumerate(steps, 1):
            lines = step if isinstance(step, list) else [step]
            body_html, css = build_text_punch({"lines": lines, "size": size, "accent_color": accent})
            batch.append((body_html, css, f"{stem}_{idx:02d}{ext}"))
        render_batch_html_to_pngs(batch)
        print(f"Rendered {len(batch)} additive_text frames -> {stem}_01..{len(batch):02d}{ext}")
        return

    if args.type == "stat_counter":
        steps = spec.get("steps", [{"label": spec.get("label", "100"), "color": spec.get("color", "#111111")}])
        size = spec.get("size", 128)
        sub = spec.get("sub", "")
        stem, ext = os.path.splitext(args.out)
        batch = []
        for idx, st in enumerate(steps, 1):
            lbl = html.escape(st.get("label", ""))
            col = st.get("color", "#111111")
            sub_html = f'<div class="sub">{html.escape(st.get("sub", sub))}</div>' if st.get("sub", sub) else ""
            css = f".wrap {{ text-align:center; }} .val {{ font-size:{size}px; font-weight:800; letter-spacing:-0.03em; color:{col}; }} .sub {{ font-size:40px; font-weight:600; color:#111111; margin-top:10px; }}"
            out_file = args.out if len(steps) == 1 else f"{stem}_{idx:02d}{ext}"
            batch.append((f'<div class="wrap"><div class="val">{lbl}</div>{sub_html}</div>', css, out_file))
        render_batch_html_to_pngs(batch)
        print(f"Rendered {len(batch)} stat_counter frame(s)")
        return

    builders = {
        "text_punch": build_text_punch,
        "meme_caption": build_meme_caption,
        "red_x": build_red_x,
        "notion_checklist": build_notion_checklist,
        "youtube_player": build_youtube_player,
        "book_cover": build_book_cover,
        "split_arrow": build_split_arrow,
    }
    body_html, css = builders[args.type](spec)
    render_batch_html_to_pngs([(body_html, css, args.out)])
    print(f"Rendered {args.type} -> {args.out}")


if __name__ == "__main__":
    main()
