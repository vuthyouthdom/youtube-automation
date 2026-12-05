#!/usr/bin/env python3
"""Render transparent 1920x1080 shot PNGs (or textured V1 canvas) using HTML/CSS + Playwright."""
import argparse
import base64
import html
import json
import mimetypes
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
    accent = spec.get("accent_color", "#8B1A1A")
    align = spec.get("align", "center")
    handwritten = spec.get("handwritten", False)
    shadow = spec.get("shadow", False)
    font_family = '"Marker Felt", "Chalkboard SE", "Comic Sans MS", sans-serif' if handwritten else 'inherit'
    weight = spec.get("weight", 500 if handwritten else 800)
    tracking = '0.02em' if handwritten else '-0.03em'
    t_shadow = '0 4px 20px rgba(0,0,0,0.88), 0 2px 6px rgba(0,0,0,0.95)' if shadow else 'none'
    css = f"""
    .wrap {{ text-align: {align}; display: flex; flex-direction: column; gap: 18px; align-items: {"flex-start" if align == "left" else "center"}; max-width: 1560px; font-family: {font_family}; }}
    .line {{ font-size: {size}px; font-weight: {weight}; letter-spacing: {tracking}; line-height: 1.15; text-shadow: {t_shadow}; }}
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
    size = spec.get("size", 56)
    accent = spec.get("accent_color", "#8B1A1A")
    color = spec.get("color", "#111111")
    handwritten = spec.get("handwritten", False)
    font_family = '"Marker Felt", "Chalkboard SE", "Comic Sans MS", sans-serif' if handwritten else 'inherit'
    weight = 500 if handwritten else 700
    tracking = '0.02em' if handwritten else '-0.02em'
    css = f"""
    body {{ align-items: flex-end; padding-bottom: 68px; }}
    .cap {{ font-family: {font_family}; font-size: {size}px; font-weight: {weight}; letter-spacing: {tracking}; color: {color}; text-align: center; }}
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


def file_to_data_uri(path_str):
    mime, _ = mimetypes.guess_type(path_str)
    mime = mime or "image/jpeg"
    with open(path_str, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_split_card(spec):
    """50/50 editorial split pairing a rounded photo/book with crisp stacked copy on Cream/Dark mood."""
    mood = spec.get("mood", "cream")
    palettes = {
        "cream": ("#FAF9F0", "#111111", "#8B1A1A"),
        "navy": ("#FAF9F0", "#111111", "#8B1A1A"),
        "dark": ("#121214", "#FFFFFF", "#EF4444"),
    }
    bg_hex, ink_hex, acc_hex = palettes.get(mood, palettes["cream"])
    side = spec.get("side", "left")
    lines = spec.get("lines", ["Your brain wires", "*every* shortcut."])
    accent = spec.get("accent_color", acc_hex)
    sub = spec.get("sub", "")

    if spec.get("book_query"):
        src = fetch_book_cover_b64(spec["book_query"])
    elif spec.get("img_path"):
        src = file_to_data_uri(spec["img_path"])
    else:
        raise SystemExit("split_card requires spec.img_path or spec.book_query")

    line_html = "".join(f'<div class="hl">{format_inline_accents(line, accent)}</div>' for line in lines)
    sub_html = f'<div class="sub">{html.escape(sub)}</div>' if sub else ""
    media_el = f'<div class="media-box"><img src="{src}" /></div>'
    copy_el = f'<div class="copy-box">{line_html}{sub_html}</div>'
    inner = f"{media_el}{copy_el}" if side == "left" else f"{copy_el}{media_el}"

    css = f"""
    body {{ background: {bg_hex}; padding: 0 120px; }}
    .row {{ width: 100%; display: flex; align-items: center; justify-content: center; gap: 84px; }}
    .media-box {{ flex: 0 0 780px; display: flex; justify-content: center; }}
    .media-box img {{ max-width: 780px; max-height: 680px; border-radius: 26px; box-shadow: 0 28px 65px rgba(0,0,0,0.42); object-fit: cover; }}
    .copy-box {{ flex: 1; display: flex; flex-direction: column; gap: 10px; }}
    .hl {{ font-size: 68px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.12; color: {ink_hex}; }}
    .sub {{ margin-top: 18px; font-size: 32px; font-weight: 500; opacity: 0.78; color: {ink_hex}; }}
    """
    return f'<div class="row">{inner}</div>', css


def build_drawn_pyramid(spec):
    """Render a parametric 5-zone hand-drawn pyramid on transparent 1920x1080."""
    ink = spec.get("ink", "#111111")
    axis_label = html.escape(spec.get("axis_label", "EFFORT TOLERANCE"))
    defaults = [
        ("ZONE 5", "FULL LOCK-IN", "#EF4444", "#FFFFFF"),
        ("ZONE 4", "HIGH FRICTION", "#F97316", "#111111"),
        ("ZONE 3", "STEADY OUTPUT", "#FBBF24", "#111111"),
        ("ZONE 2", "WARM-UP", "#FDE68A", "#111111"),
        ("ZONE 1", "EASY COMFORT", "#93C5FD", "#111111"),
    ]
    zones = spec.get("zones", [])
    rows = []
    for i in range(5):
        z = zones[i] if i < len(zones) else {}
        tag = html.escape(z.get("tag", defaults[i][0]))
        lbl = html.escape(z.get("label", defaults[i][1]))
        fill = z.get("fill", defaults[i][2])
        tcol = z.get("text_color", defaults[i][3])
        rows.append((tag, lbl, fill, tcol))

    polys = [
        ("510,120 710,120 742,248 478,248", 174, 212),
        ("478,248 742,248 784,380 436,380", 304, 344),
        ("436,380 784,380 826,512 394,512", 436, 476),
        ("394,512 826,512 870,644 350,644", 568, 608),
        ("350,644 870,644 916,784 304,784", 704, 744),
    ]
    tiers_svg = []
    for (pts, ty1, ty2), (tag, lbl, fill, tcol) in zip(polys, rows):
        tiers_svg.append(
            f'<polygon points="{pts}" fill="{fill}" stroke="{ink}" stroke-width="5" stroke-linejoin="round"/>'
            f'<text x="610" y="{ty1}" fill="{tcol}" stroke="none" font-size="26" font-weight="800" text-anchor="middle">{tag}</text>'
            f'<text x="610" y="{ty2}" fill="{tcol}" stroke="none" font-size="24" font-weight="700" text-anchor="middle">{lbl}</text>'
        )
    svg = f"""
    <svg width="1360" height="860" viewBox="0 0 1120 860" xmlns="http://www.w3.org/2000/svg">
      <defs><filter id="hd"><feTurbulence type="fractalNoise" baseFrequency="0.025" numOctaves="2" seed="9" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.2"/></filter></defs>
      <g filter="url(#hd)">
        <path d="M180 780 L180 120" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>
        <polyline points="158,154 180,114 202,154" fill="none" stroke="{ink}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="128" y="450" fill="{ink}" font-size="34" font-weight="800" text-anchor="middle" transform="rotate(-90 128 450)">{axis_label}</text>
        {"".join(tiers_svg)}
      </g>
    </svg>
    """
    return svg, ""


def build_drawn_cycle(spec):
    """Render a 4-node circular habit/dopamine feedback loop on transparent 1920x1080."""
    title = html.escape(spec.get("title", "THE DOPAMINE TRAP LOOP"))
    ink = spec.get("ink", "#111111")
    arr = spec.get("arrow_color", "#EF4444")
    nodes = spec.get("nodes", [
        "Watch someone else's\nYear 5 highlight reel",
        "Brain gets a\nfree reward hit",
        "Feel drained + delay\nyour own Day 1",
        "Open the feed\nagain at 1 AM",
    ])

    def lines_svg(text, x, y0):
        parts = [html.escape(l) for l in text.split("\n")[:2]]
        return "".join(f'<text x="{x}" y="{y0 + idx * 42}" font-size="32" font-weight="700" fill="{ink}" text-anchor="middle">{p}</text>' for idx, p in enumerate(parts))

    svg = f"""
    <svg width="1440" height="860" viewBox="0 0 1440 860" xmlns="http://www.w3.org/2000/svg">
      <defs><filter id="hd"><feTurbulence type="fractalNoise" baseFrequency="0.024" numOctaves="2" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.2"/></filter></defs>
      <g filter="url(#hd)">
        <text x="720" y="96" font-size="48" font-weight="800" fill="{ink}" text-anchor="middle" text-decoration="underline">{title}</text>
        <g fill="none" stroke="{arr}" stroke-width="8" stroke-linecap="round">
          <path d="M945 225 Q1100 265 1130 375"/><polyline points="1104,363 1133,383 1146,351"/>
          <path d="M1125 515 Q1075 635 935 668"/><polyline points="957,642 929,670 965,684"/>
          <path d="M505 668 Q365 635 320 515"/><polyline points="306,547 318,509 348,531"/>
          <path d="M322 375 Q365 265 500 225"/><polyline points="474,208 506,224 484,250"/>
        </g>
        {lines_svg(nodes[0], 720, 212)}
        {lines_svg(nodes[1], 1165, 442)}
        {lines_svg(nodes[2], 720, 676)}
        {lines_svg(nodes[3], 275, 442)}
      </g>
    </svg>
    """
    return svg, ""


def build_drawn_calendar(spec):
    """Render an editorial 28-day calendar card with weekday headers, shadow depth, and crimson stamp cells."""
    title = html.escape(spec.get("title", 'MONTH OF "TOMORROW"'))
    badge = html.escape(spec.get("badge", "REPEAT CYCLE"))
    ink = spec.get("ink", "#111111")
    highlights = spec.get("highlights", {"2": "new plan", "5": "reset day 1", "8": "binged reels", "17": "next Monday"})
    active_days = spec.get("active_days")
    if active_days is not None:
        active_set = {str(d) for d in active_days}
    else:
        active_set = set(highlights.keys())

    weekdays = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    hdr_html = "".join(f'<div class="wd">{d}</div>' for d in weekdays)

    cells_html = []
    for day in range(1, 29):
        note = highlights.get(str(day)) if str(day) in active_set else None
        if note:
            cells_html.append(
                f'<div class="cell hit">'
                f'<span class="dnum">{day}</span>'
                f'<span class="note">{html.escape(note)}</span>'
                f'</div>'
            )
        else:
            cells_html.append(f'<div class="cell"><span class="dnum">{day}</span></div>')

    css = f"""
    .cal-card {{
      width: 1320px; background: #FFFFFF; border: 5px solid {ink}; border-radius: 28px;
      padding: 34px 40px 40px; box-shadow: 0 26px 64px rgba(0,0,0,0.14);
      display: flex; flex-direction: column; gap: 18px;
    }}
    .cal-top {{ display: flex; align-items: center; justify-content: space-between; padding: 0 6px 8px; border-bottom: 3px solid #E4E4E7; }}
    .cal-title {{ font-size: 46px; font-weight: 800; letter-spacing: -0.03em; color: {ink}; }}
    .cal-badge {{ background: #EF4444; color: #FFFFFF; font-size: 22px; font-weight: 800; letter-spacing: 0.06em; padding: 10px 20px; border-radius: 999px; }}
    .wd-row {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; }}
    .wd {{ text-align: center; font-size: 20px; font-weight: 800; letter-spacing: 0.08em; color: #52525B; }}
    .grid {{ display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; }}
    .cell {{
      height: 118px; border: 2.5px solid #D4D4D8; border-radius: 14px; background: #FAFAFA;
      padding: 10px 12px; display: flex; flex-direction: column; justify-content: space-between;
    }}
    .cell.hit {{
      background: rgba(239,68,68,0.12); border: 4px solid #EF4444;
      box-shadow: 0 8px 20px rgba(239,68,68,0.16);
    }}
    .dnum {{ font-size: 20px; font-weight: 700; color: {ink}; line-height: 1; }}
    .cell.hit .dnum {{ color: #EF4444; font-weight: 800; }}
    .note {{ font-size: 23px; font-weight: 800; color: #8B1A1A; line-height: 1.15; text-align: center; margin: auto 0; }}
    """
    badge_el = f'<div class="cal-badge">{badge}</div>' if badge else ""
    body = f'<div class="cal-card"><div class="cal-top"><div class="cal-title">{title}</div>{badge_el}</div><div class="wd-row">{hdr_html}</div><div class="grid">{"".join(cells_html)}</div></div>'
    return body, css


def build_study_bar_chart(spec):
    """Render an empirical horizontal bar chart card with crimson highlighted rows (ZrNhJ5YtUdg)."""
    title = html.escape(spec.get("title", "Perceived Progress vs. Actual Output"))
    axis = html.escape(spec.get("axis", "Dopamine hit vs. measurable real-world output"))
    rows = spec.get("rows", [
        {"label": "Watching 2hr reels at 1 AM", "pct": 92, "highlight": True},
        {"label": "Planning a new Notion setup", "pct": 80, "highlight": True},
        {"label": "Saving 40 workout threads", "pct": 66, "highlight": False},
        {"label": "Doing 20 min messy first rep", "pct": 28, "highlight": False},
        {"label": "Logging Day 1 boring streak", "pct": 18, "highlight": False},
    ])
    row_html = []
    for r in rows:
        hi = r.get("highlight", False)
        cls = "bar-row hi" if hi else "bar-row"
        pct = max(5, min(100, int(r.get("pct", 50))))
        lbl = html.escape(r.get("label", ""))
        row_html.append(
            f'<div class="{cls}"><div class="r-lbl">{lbl}</div>'
            f'<div class="track"><div class="fill" style="width:{pct}%"></div></div></div>'
        )
    css = """
    .chart-card {
      width: 1280px; background: #FFFFFF; border-radius: 26px; padding: 52px 60px;
      box-shadow: 0 30px 70px rgba(0,0,0,0.22), 0 0 0 2px #E4E4E7; color: #111111;
    }
    .c-title { font-size: 40px; font-weight: 800; letter-spacing: -0.02em; text-align: center; margin-bottom: 38px; }
    .rows { display: flex; flex-direction: column; gap: 22px; }
    .bar-row { display: flex; align-items: center; gap: 24px; }
    .r-lbl { width: 450px; text-align: right; font-size: 26px; font-weight: 600; color: #3F3F46; }
    .bar-row.hi .r-lbl { color: #8B1A1A; font-weight: 800; }
    .track { flex: 1; height: 34px; background: #F4F4F5; border-radius: 8px; overflow: hidden; }
    .fill { height: 100%; background: #64748B; border-radius: 8px; }
    .bar-row.hi .fill { background: linear-gradient(90deg, rgba(239,68,68,0.45), #EF4444); }
    .axis { margin-top: 28px; text-align: center; font-size: 22px; font-weight: 600; color: #71717A; }
    """
    return f'<div class="chart-card"><div class="c-title">{title}</div><div class="rows">{"".join(row_html)}</div><div class="axis">{axis}</div></div>', css


def build_clip_overlay(spec):
    """Render transparent 1920x1080 callouts (dashed lines, arrows, circles, pills) over movie clips."""
    parts = []
    for line in spec.get("dashed", []):
        col = line.get("color", "#EF4444")
        parts.append(
            f'<line x1="{line["x1"]}" y1="{line["y1"]}" x2="{line["x2"]}" y2="{line["y2"]}" '
            f'stroke="{col}" stroke-width="12" stroke-dasharray="22 14" stroke-linecap="round"/>'
        )
    for arr in spec.get("arrows", []):
        col = arr.get("color", "#EF4444")
        x1, y1, x2, y2 = arr["x1"], arr["y1"], arr["x2"], arr["y2"]
        parts.append(
            f'<defs><marker id="ah" markerWidth="6" markerHeight="6" refX="4.5" refY="3" orient="auto">'
            f'<polygon points="0 0, 6 3, 0 6" fill="{col}"/></marker></defs>'
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="12" stroke-linecap="round" marker-end="url(#ah)"/>'
        )
    for c in spec.get("circles", []):
        col = c.get("color", "#EF4444")
        parts.append(f'<circle cx="{c["cx"]}" cy="{c["cy"]}" r="{c.get("r", 70)}" fill="none" stroke="{col}" stroke-width="10"/>')

    tags_html = []
    for t in spec.get("tags", []):
        bg = t.get("bg", "#EF4444")
        fg = t.get("fg", "#FFFFFF")
        tags_html.append(
            f'<div style="position:absolute;left:{t["x"]}px;top:{t["y"]}px;transform:translate(-50%,-50%);'
            f'background:{bg};color:{fg};padding:12px 26px;border-radius:14px;font-size:36px;font-weight:800;'
            f'box-shadow:0 12px 30px rgba(0,0,0,0.45);">{html.escape(t.get("text",""))}</div>'
        )

    svg = f'<svg width="1920" height="1080" viewBox="0 0 1920 1080" style="position:absolute;inset:0">{"".join(parts)}</svg>'
    return f'{svg}{"".join(tags_html)}', "body { display:block; position:relative; }"


def build_battery_meter(spec):
    """Segmented capacity battery meter with dashed threshold line, pointer badge, and unused reserve callout."""
    title = html.escape(spec.get("title", "WILLPOWER THRESHOLD"))
    total = max(4, min(12, int(spec.get("total", 10))))
    filled = max(1, min(total, int(spec.get("filled", 4))))
    stop_lbl = html.escape(spec.get("stop_label", "STOP"))
    unused_lbl = html.escape(spec.get("unused_label", f"{round((total - filled) / total * 100)}% STILL UNUSED"))
    fill_col = spec.get("fill_color", "#EF4444")
    segs = "".join(
        f'<div class="seg{" active" if i < filled else ""}" style="background:{"linear-gradient(180deg, " + fill_col + " 0%, #B91C1C 100%)" if i < filled else "#E4E4E7"}"></div>'
        for i in range(total)
    )
    stop_pct = (filled / total) * 100
    css = f"""
    .wrap {{ display:flex; flex-direction:column; align-items:center; gap:36px; }}
    .title {{ font-size:56px; font-weight:800; letter-spacing:-0.03em; color:#111111; margin-bottom:76px; }}
    .meter-stage {{ position:relative; display:flex; align-items:center; }}
    .stop-tag {{
      position:absolute; top:-108px; left:calc({stop_pct}% - 76px); width:152px; text-align:center;
      background:#EF4444; color:#FFFFFF; font-size:26px; font-weight:800; padding:12px 16px;
      border-radius:14px; box-shadow:0 10px 24px rgba(239,68,68,0.35);
    }}
    .stop-tag::after {{
      content:""; position:absolute; left:50%; bottom:-10px; transform:translateX(-50%);
      border-left:10px solid transparent; border-right:10px solid transparent; border-top:10px solid #EF4444;
    }}
    .thresh-line {{
      position:absolute; top:-34px; bottom:-18px; left:calc({stop_pct}% - 2px);
      border-left:4px dashed #EF4444; pointer-events:none; z-index:2;
    }}
    .shell {{
      width:1080px; padding:22px; border:8px solid #111111; border-radius:28px; background:#FFFFFF;
      display:grid; grid-template-columns:repeat({total}, 1fr); gap:14px;
      box-shadow:0 24px 60px rgba(0,0,0,0.14); position:relative;
    }}
    .seg {{ height:164px; border-radius:12px; }}
    .seg.active {{ box-shadow: inset 0 2px 0 rgba(255,255,255,0.28); }}
    .cap {{ width:34px; height:96px; background:#111111; border-radius:0 12px 12px 0; }}
    .unused {{ font-size:40px; font-weight:800; color:#8B1A1A; letter-spacing:0.01em; }}
    """
    return f'<div class="wrap"><div class="title">{title}</div><div class="meter-stage"><div class="stop-tag">{stop_lbl}</div><div class="shell"><div class="thresh-line"></div>{segs}</div><div class="cap"></div></div><div class="unused">{unused_lbl}</div></div>', css


def build_trio_cards(spec):
    """Two muted extreme cards flanking a bold center sweet-spot hero card (fyKwMeAQpnc)."""
    lt = html.escape(spec.get("left_title", "ALL DAY"))
    ls = html.escape(spec.get("left_sub", "Zero effort"))
    rt = html.escape(spec.get("right_title", "BURN OUT"))
    rs = html.escape(spec.get("right_sub", "Panic hustle"))
    ct = html.escape(spec.get("center_title", "SWEET SPOT"))
    cs = html.escape(spec.get("center_sub", "Daily 45m reps"))
    css = """
    .trio { display:flex; align-items:center; justify-content:center; gap:44px; }
    .side {
      width:400px; min-height:380px; background:#FEE2E2; border:4px solid #EF4444; border-radius:28px;
      padding:36px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:14px;
      box-shadow:0 18px 40px rgba(0,0,0,0.12);
    }
    .side .hd { font-size:44px; font-weight:800; color:#8B1A1A; letter-spacing:-0.02em; }
    .side .sb { font-size:28px; font-weight:600; color:#52525B; }
    .center {
      width:520px; min-height:500px; background:#D1FAE5; border:6px solid #10B981; border-radius:32px;
      padding:44px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; gap:18px;
      box-shadow:0 30px 70px rgba(16,185,129,0.22);
    }
    .center .hd { font-size:56px; font-weight:800; color:#065F46; letter-spacing:-0.03em; }
    .center .sb { font-size:32px; font-weight:600; color:#111111; }
    """
    return (
        f'<div class="trio">'
        f'<div class="side"><div class="hd">{lt}</div><div class="sb">{ls}</div></div>'
        f'<div class="center"><div class="hd">{ct}</div><div class="sb">{cs}</div></div>'
        f'<div class="side"><div class="hd">{rt}</div><div class="sb">{rs}</div></div>'
        f'</div>'
    ), css


def build_lock_chapter(spec):
    """Bold chapter number + padlock reveal icon + crisp or blurred chapter title (fyKwMeAQpnc)."""
    num = html.escape(str(spec.get("num", "02")))
    title = html.escape(spec.get("title", "Why Focus Breaks"))
    unlocked = bool(spec.get("unlocked", True))
    mood = spec.get("mood", "cream")
    palettes = {"cream": ("#FAF9F0", "#111111", "#8B1A1A"), "navy": ("#FAF9F0", "#111111", "#8B1A1A"), "dark": ("#121214", "#FFFFFF", "#EF4444")}
    bg, ink, acc = palettes.get(mood, palettes["cream"])
    blur_style = "" if unlocked else "filter: blur(10px); opacity: 0.45;"
    shackle = "M18 22 V14 A10 10 0 0 1 38 14" if unlocked else "M18 24 V14 A10 10 0 0 1 38 14 V24"
    lock_svg = f'<svg width="68" height="68" viewBox="0 0 56 56" fill="none"><path d="{shackle}" stroke="{ink}" stroke-width="5" stroke-linecap="round"/><rect x="12" y="24" width="32" height="24" rx="6" fill="{acc}" stroke="{ink}" stroke-width="4"/></svg>'
    css = f"""
    body {{ background:{bg}; }}
    .ch {{ display:flex; align-items:center; justify-content:center; gap:52px; max-width:1520px; }}
    .num {{ font-size:164px; font-weight:800; color:{acc}; letter-spacing:-0.05em; line-height:1; }}
    .title {{ font-size:84px; font-weight:800; color:{ink}; letter-spacing:-0.03em; {blur_style} }}
    """
    return f'<div class="ch"><div class="num">{num}</div>{lock_svg}<div class="title">{title}</div></div>', css


def build_kinetic_block(spec):
    """Editorial canvas with centered/additive punch copy in strict black + red (no blue background)."""
    mood = spec.get("mood", "cream")
    palettes = {"cream": ("#FAF9F0", "#111111", "#8B1A1A"), "navy": ("#FAF9F0", "#111111", "#8B1A1A"), "dark": ("#121214", "#FFFFFF", "#EF4444")}
    bg, ink, acc = palettes.get(mood, palettes["cream"])
    micro = spec.get("micro", ["What", "they", "know", "is"])
    hero = format_inline_accents(spec.get("hero", "*connected.*"), acc)
    phrase = " ".join(micro) + " " + hero if micro else hero
    css = f"body {{ background:{bg}; }} .hero {{ max-width:1480px; text-align:center; font-size:108px; font-weight:800; letter-spacing:-0.03em; line-height:1.18; color:{ink}; }}"
    return f'<div class="hero">{phrase}</div>', css


def build_headline_stack(spec):
    """Tilted article headline strip cards stacked cleanly on transparent canvas (ZrNhJ5YtUdg)."""
    headlines = spec.get("headlines", ["WHY YOUR BRAIN CRAVES SHORTCUTS", "THE HIDDEN COST OF PASSIVE SCROLLING", "HOW DOPAMINE WARPS PATIENCE"])
    tilts = [-3.2, 2.1, -1.8, 2.8]
    cards = []
    for i, hl in enumerate(headlines[:4]):
        rot = tilts[i % len(tilts)]
        cards.append(f'<div class="hl-card" style="transform:rotate({rot}deg)">{html.escape(hl)}</div>')
    css = """
    .stack { display:flex; flex-direction:column; align-items:center; gap:26px; }
    .hl-card {
      background:#FFFFFF; color:#111111; font-size:46px; font-weight:800; letter-spacing:-0.02em;
      padding:24px 52px; border-radius:14px; border:2px solid #E4E4E7;
      box-shadow:0 22px 50px rgba(0,0,0,0.28);
    }
    """
    return f'<div class="stack">{"".join(cards)}</div>', css


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", required=True, choices=[
        "canvas", "text_punch", "additive_text", "stat_counter",
        "meme_caption", "red_x", "notion_checklist", "youtube_player",
        "book_cover", "split_arrow", "split_card", "drawn_pyramid",
        "drawn_cycle", "drawn_calendar", "study_bar_chart", "clip_overlay",
        "battery_meter", "trio_cards", "lock_chapter", "kinetic_block", "headline_stack"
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

    if args.type == "drawn_calendar" and spec.get("progressive"):
        highlights = spec.get("highlights", {"2": "new plan", "5": "reset day 1", "8": "binged reels", "17": "next Monday"})
        keys = list(highlights.keys())
        stem, ext = os.path.splitext(args.out)
        batch = []
        for idx in range(1, len(keys) + 1):
            step_spec = dict(spec)
            step_spec["active_days"] = keys[:idx]
            body_html, css = build_drawn_calendar(step_spec)
            batch.append((body_html, css, f"{stem}_{idx:02d}{ext}"))
        render_batch_html_to_pngs(batch)
        print(f"Rendered {len(batch)} progressive drawn_calendar frames -> {stem}_01..{len(batch):02d}{ext}")
        return

    if args.type == "battery_meter" and spec.get("steps"):
        steps = spec["steps"]
        stem, ext = os.path.splitext(args.out)
        batch = []
        for idx, st in enumerate(steps, 1):
            step_spec = {**spec, **st}
            body_html, css = build_battery_meter(step_spec)
            batch.append((body_html, css, f"{stem}_{idx:02d}{ext}"))
        render_batch_html_to_pngs(batch)
        print(f"Rendered {len(batch)} progressive battery_meter frames -> {stem}_01..{len(batch):02d}{ext}")
        return

    builders = {
        "text_punch": build_text_punch,
        "meme_caption": build_meme_caption,
        "red_x": build_red_x,
        "notion_checklist": build_notion_checklist,
        "youtube_player": build_youtube_player,
        "book_cover": build_book_cover,
        "split_arrow": build_split_arrow,
        "split_card": build_split_card,
        "drawn_pyramid": build_drawn_pyramid,
        "drawn_cycle": build_drawn_cycle,
        "drawn_calendar": build_drawn_calendar,
        "study_bar_chart": build_study_bar_chart,
        "clip_overlay": build_clip_overlay,
        "battery_meter": build_battery_meter,
        "trio_cards": build_trio_cards,
        "lock_chapter": build_lock_chapter,
        "kinetic_block": build_kinetic_block,
        "headline_stack": build_headline_stack,
    }
    body_html, css = builders[args.type](spec)
    render_batch_html_to_pngs([(body_html, css, args.out)])
    print(f"Rendered {args.type} -> {args.out}")


if __name__ == "__main__":
    main()
