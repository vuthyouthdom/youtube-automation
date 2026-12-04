---
name: editing-shots
description: Reusable visual shot & full-stage scene library for faceless YouTube editing (8 scene types, custom scene SVGs via render_scene.py, word-by-word additive text, strict 2-color text punches, 60-65% centered meme cutaways, 35% inset reactions, real book covers, stat counters, red X slams). Use during /edit before collecting or generating any batch visuals.
---

# Editing Shots & Scene Library (`editing-shots`)

> **Core Rule**: Think in **small, unified, full-stage scenes (`1.5–4s`)** (`docs/scene-architecture.md`), never a rigid 2-column split (`character left | text/meme right`) and never expression-only sample poses. Every foreground shot is a **transparent PNG** (`tools/visuals/render_scene.py` or `tools/visuals/render_shot.py`) or a **real/cropped asset** placed on `V2`–`V5` over the textured `V1` brand canvas.

## 1. The 8 Scene Types & 32 Style Variants (`library/scenes/`)

Browse all previews in `library/_catalog_sheet.png`, full 4-pillar specs in `docs/editing-foundation.md`, or query via `.venv/bin/python tools/visuals/library_tool.py list`.

| Scene Type | Style Variants (inside `library/scenes/<type>/<style>/`) |
| :--- | :--- |
| **`stick_scene`** | `environment_room`, `metaphor_action`, `mirror_self`, `crowd_audience` |
| **`dialogue_scene`** | `thought_bubble_clash`, `presenter_whiteboard`, `mentor_helper` |
| **`diagram_scene`** | `equation_compare`, `additive_bracket_list`, `chart_or_pie`, `hub_and_spokes`, `timeline_steps`, `blurred_box_zoom` |
| **`inset_reaction`** | `shrug_plus_float`, `presenter_plus_card`, `thought_bubble_meme`, `ken_burns_archival`, `screen_recording_zoom` |
| **`meme_cutaway`** | `centered_framed`, `blurred_broll_overlay`, `labeled_meme` |
| **`text_punch`** | `blunt_center`, `additive_word_build`, `sticky_header_stage`, `callout_pointer` |
| **`chapter_card`** | `hero_prop_card`, `signpost_card`, `held_sign_card`, `minimal_text_card` |
| **`red_x_slam`** | `slam_over_scene`, `strikethrough_text`, `thought_bubble_crossed` |

---

## 2. Shot & Scene Tools (`tools/visuals/`)

| Shot Type | Track | Rendering / Sourcing Method | Rules |
| :--- | :--- | :--- | :--- |
| **`library_tool.py`** | `V2`–`V5` | `library_tool.py compose <type>/<style> --theme stick_cream --out <out.png>` | Composes `library/scenes/` templates + `library/props/` (`{{prop:cat/name@x,y,s}}`) into `1920x1080` PNGs. |
| **`scene_svg`** | `V2` | `render_scene.py --svg <path.svg> --theme stick_cream` (`960x540` → `1920x1080` transparent PNG) | Supports `--theme` tokens & `{{prop:...}}` embedding; inspect 1 rendered PNG via `read_file` before placing. |
| **`canvas`** | `V1` | `render_shot.py --type canvas` (e.g. `#FAF9F0` + subtle `2–3%` paper grain, or `grid: true`) | Continuous `0.0s → end` background track; never flat dead solid. |
| **`text_punch`** | `V4` | `render_shot.py --type text_punch` (transparent PNG, strictly 2 colors: `#111111` + `#EF4444`) | `1–4` words max per beat; supports `*accent*`, `strike: true`, and `handwritten: true`; never add a 3rd text color. |
| **`additive_text`** | `V4` | `render_shot.py --type additive_text` (or chained `text_punch` frames with `handwritten: true`) | Builds word-by-word synced to `words_tight.json` (`0.16–0.4s` per step); strictly 2 text colors. |
| **`meme_gif`** | `V3` | Real reaction MP4 (`assets/memes/`), `60–65%` centered (`meme_cutaway`) or `30–40%` (`inset_reaction`) + FilmCraft `drop_shadow` | Calculate `scale = (target_pct * 1080 / native_h) * 100`; disable meme audio (`audio: false`); never bake canvas color into the file. |
| **`meme_caption`** | `V4` | `render_shot.py --type text_punch` positioned at `[960, 895]` (or below inset) | `2–4` words max, popping in `+0.3s` after the meme. |
| **`red_x`** | `V5` | `render_shot.py --type red_x` (transparent bold hand-drawn `#EF4444` X overlay) | Slams directly over the rejected `V2`/`V3` subject (`+0.35–0.6s` after base). |
| **`stat_counter`** | `V3`/`V4` | `render_shot.py --type stat_counter` (outputs escalating counter PNGs e.g. `10 → 100 → 200`) | Great for numbers, money, or escalating scores. |
| **`book_cover`** | `V3` | `render_shot.py --type book_cover` (fetches real cover via Open Library + CSS shadow) | Use only when a book is explicitly cited; zero corner badges. |
| **`split_arrow`** | `V2`/`V3` | `render_shot.py --type split_arrow` (transparent PNG, two cards + curved SVG arrow) | Great for quick cause/effect or *Before → After* beats. |
| **`webpage_snap`** | `V3` | `tools/visuals/snap.py --url "<url>"` (`1920x1080` real browser screenshot) | Scale to `~75%` on `V3` with `drop_shadow` over `V1`. |

## 3. Hand-Drawn Stick-Man SVG Preset (for Paper + Ink Channels)
- ViewBox `0 0 960 540` (`render_scene.py` outputs `1920x1080` transparent PNG at `2x` scale).
- Include `<filter id="handDrawn">` (`feTurbulence baseFrequency="0.032" numOctaves="2" seed="7"` + `feDisplacementMap scale="1.8"`).
- Palette: `#111111` ink (`stroke-width="4–5"`), `#5B4B8A` purple accents/labels, `#EF4444` warning/red-X accents, `#F59E0B` warm glow/sun accents. Zero `drop_shadow` on `V2` ink scenes.
- **Liveness Default**: Hold steady clean scene PNGs per beat (`1.5–4s`) with FilmCraft `motion` drift (`100 → 104`); never use `0.25–0.35s` frame-boil/blink loops or rapid 1-second facial expression swaps.
