#!/usr/bin/env python3
"""Match script phrases to words_tight.json timestamps and emit audio-locked PNGs + cue JSON."""
import argparse
import html
import json
import os
import re
from pathlib import Path
from render_shot import render_batch_html_to_pngs, format_inline_accents

TICKS_PER_SEC = 254016000000


def norm(tok):
    return re.sub(r"[^a-z0-9]", "", tok.lower())


def load_flat_words(words_path):
    data = json.loads(Path(words_path).read_text(encoding="utf-8"))
    flat = []
    for seg in data:
        for w in seg.get("words", []):
            flat.append({
                "w": w["w"],
                "n": norm(w["w"]),
                "s": float(w["s"]),
                "e": float(w["e"]),
            })
    return flat


def find_phrase(flat, phrase, after_s=0.0):
    target_tokens = [norm(t) for t in phrase.split() if norm(t)]
    if not target_tokens:
        raise SystemExit("Empty search phrase")
    for idx in range(len(flat) - len(target_tokens) + 1):
        if flat[idx]["s"] < after_s - 0.15:
            continue
        window = [flat[idx + k]["n"] for k in range(len(target_tokens))]
        if window == target_tokens:
            return flat[idx:idx + len(target_tokens)]
    raise SystemExit(f"Could not locate '{phrase}' after {after_s}s in words_tight.json")


def render_locked_frames(matched, style, stem, out_dir, color="#111111", accent="#8B1A1A", shadow=False):
    """Render audio-locked transparent PNGs: additive, scatter, or single-word flash."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    words = [m["w"].strip() for m in matched]
    jobs = []
    cues = []

    if style == "flash":
        t_shadow = "0 4px 20px rgba(0,0,0,0.88)" if shadow else "none"
        for i, m in enumerate(matched):
            out_file = out_dir / f"{stem}_{i + 1:02d}.png"
            w_txt = html.escape(m["w"].strip())
            w_col = accent if i == len(matched) - 1 else color
            css = f".w {{ font-size: 124px; font-weight: 800; letter-spacing: -0.03em; color: {w_col}; text-shadow: {t_shadow}; }}"
            jobs.append((f'<div class="w">{w_txt}</div>', css, str(out_file)))
            end_t = matched[i + 1]["s"] if i + 1 < len(matched) else m["e"]
            cues.append({
                "file": out_file.name,
                "word": m["w"],
                "start_s": round(m["s"], 3),
                "end_s": round(end_t, 3),
                "start_ticks": round(m["s"] * TICKS_PER_SEC),
                "duration_ticks": round(max(0.08, end_t - m["s"]) * TICKS_PER_SEC),
            })
    elif style == "scatter":
        positions = [
            (280, 260), (680, 310), (1080, 250), (1440, 330),
            (380, 560), (960, 580), (1480, 560), (960, 760),
        ]
        t_shadow = "0 4px 18px rgba(0,0,0,0.85)" if shadow else "none"
        for i, m in enumerate(matched):
            out_file = out_dir / f"{stem}_{i + 1:02d}.png"
            items_html = []
            for j in range(i + 1):
                px, py = positions[j % len(positions)]
                is_last = (j == len(matched) - 1)
                w_col = accent if is_last else color
                sz = 128 if is_last else 58
                items_html.append(
                    f'<div style="position:absolute;left:{px}px;top:{py}px;transform:translate(-50%,-50%);'
                    f'font-size:{sz}px;font-weight:800;letter-spacing:-0.03em;color:{w_col};text-shadow:{t_shadow};">'
                    f'{html.escape(words[j])}</div>'
                )
            css = "body { display:block; position:relative; }"
            jobs.append(("".join(items_html), css, str(out_file)))
            end_t = matched[i + 1]["s"] if i + 1 < len(matched) else matched[-1]["e"]
            cues.append({
                "file": out_file.name,
                "word": m["w"],
                "start_s": round(m["s"], 3),
                "end_s": round(end_t, 3),
                "start_ticks": round(m["s"] * TICKS_PER_SEC),
                "duration_ticks": round(max(0.08, end_t - m["s"]) * TICKS_PER_SEC),
            })
    else:  # additive inline/line build
        t_shadow = "0 4px 18px rgba(0,0,0,0.85)" if shadow else "none"
        for i, m in enumerate(matched):
            out_file = out_dir / f"{stem}_{i + 1:02d}.png"
            spans = []
            for j in range(i + 1):
                txt = words[j]
                if j == len(matched) - 1:
                    spans.append(f'<span style="color:{accent}">{html.escape(txt)}</span>')
                else:
                    spans.append(html.escape(txt))
            css = f".wrap {{ max-width:1480px; text-align:center; font-size:96px; font-weight:800; letter-spacing:-0.03em; line-height:1.18; color:{color}; text-shadow:{t_shadow}; }}"
            jobs.append((f'<div class="wrap">{" ".join(spans)}</div>', css, str(out_file)))
            end_t = matched[i + 1]["s"] if i + 1 < len(matched) else matched[-1]["e"]
            cues.append({
                "file": out_file.name,
                "word": m["w"],
                "start_s": round(m["s"], 3),
                "end_s": round(end_t, 3),
                "start_ticks": round(m["s"] * TICKS_PER_SEC),
                "duration_ticks": round(max(0.08, end_t - m["s"]) * TICKS_PER_SEC),
            })

    render_batch_html_to_pngs(jobs)
    cue_path = out_dir / f"{stem}_cue.json"
    cue_path.write_text(json.dumps(cues, indent=2) + "\n", encoding="utf-8")
    return cues, cue_path


def main():
    ap = argparse.ArgumentParser(description="Inspect and render word-locked timing cues from words_tight.json.")
    ap.add_argument("--words", required=True, help="Path to audio/words_tight.json")
    ap.add_argument("--phrase", required=True, help="Spoken phrase to match cleanly")
    ap.add_argument("--after", type=float, default=0.0, help="Search start time in seconds")
    ap.add_argument("--style", choices=["inspect", "additive", "scatter", "flash"], default="inspect")
    ap.add_argument("--out-dir", default=".", help="Output directory for PNGs & cue JSON")
    ap.add_argument("--stem", default="sync", help="Filename stem for rendered word PNGs")
    ap.add_argument("--color", default="#111111")
    ap.add_argument("--accent", default="#8B1A1A")
    ap.add_argument("--shadow", action="store_true")
    args = ap.parse_args()

    flat = load_flat_words(args.words)
    matched = find_phrase(flat, args.phrase, after_s=args.after)
    for m in matched:
        print(f"  {m['s']:7.3f}s -> {m['e']:7.3f}s ({round(m['s'] * TICKS_PER_SEC):>15d} ticks) | {m['w']}")

    if args.style != "inspect":
        cues, cue_path = render_locked_frames(
            matched, args.style, args.stem, args.out_dir,
            color=args.color, accent=args.accent, shadow=args.shadow,
        )
        print(f"Rendered {len(cues)} audio-locked PNGs -> {cue_path}")


if __name__ == "__main__":
    main()
