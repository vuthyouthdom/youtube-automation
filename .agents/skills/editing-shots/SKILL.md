---
name: editing-shots
description: Reusable visual shot library and asset rules for faceless YouTube editing (word-by-word additive text, strict 2-color text punches, 60% framed reaction GIFs/memes, real book/product covers, stat counters, red X & meme caption overlays, and HTML/CSS Playwright UI mockups). Use during /edit before collecting or generating any batch visuals.
---

# Editing Shots Library (`editing-shots`)

> **Core Rule**: Never draw fake UI boxes or stick-figure cartoons in Python Pillow. Every foreground shot is a **transparent PNG** (rendered via `tools/visuals/render_shot.py` using HTML/CSS + Playwright) or a **real/cropped asset** placed on `V2`–`V5` over the textured `V1` brand canvas.

## 1. Shot Categories & Standards

| Shot Type | Track | Rendering / Sourcing Method | Rules |
| :--- | :--- | :--- | :--- |
| **`canvas`** | `V1` | `render_shot.py --type canvas` (e.g. `#FAF9F0` + subtle `2–3%` paper grain, or `grid: true`) | Continuous `0.0s → end` background track; never flat dead solid. |
| **`additive_text`** | `V4` | `render_shot.py --type additive_text` (outputs `_01.png`, `_02.png`, ... inside one Playwright pass) | Builds word-by-word synced to `words_tight.json` (`0.16–0.4s` per step); strictly 2 text colors (`#111111` + `#EF4444`). |
| **`text_punch`** | `V4` | `render_shot.py --type text_punch` (transparent PNG, strictly 2 colors: `#111111` + `#EF4444`) | `1–4` words max per beat; supports `*accent*` & `strike: true`; never add a 3rd text color. |
| **`meme_gif`** | `V3` | Real reaction MP4/GIF (`assets/memes/`), **~`60%` frame height** (`~648px` tall) + FilmCraft `drop_shadow` | Calculate `scale = (0.60 * 1080 / native_h) * 100`; never bake canvas color into the file. |
| **`meme_caption`** | `V4` | `render_shot.py --type meme_caption` (transparent PNG, bottom-aligned label beneath a `60%` meme) | `2–4` words max (`BACKWARDS LAW`), popping in `+0.3s` after the meme. |
| **`red_x`** | `V5` | `render_shot.py --type red_x` (transparent bold hand-drawn `#EF4444` X overlay) | Slams over any `V2`/`V3` scene on rejection/failure beats (`+0.3–0.6s` after base). |
| **`stat_counter`** | `V3`/`V4` | `render_shot.py --type stat_counter` (outputs escalating counter PNGs e.g. `10 → 100 → 200`) | Great for numbers, money, or escalating scores. |
| **`book_cover`** | `V3` | `render_shot.py --type book_cover` (fetches real cover via Open Library + CSS shadow & badge) | Never draw a fake book rectangle. |
| **`ui_youtube`** | `V3` | `render_shot.py --type youtube_player` (transparent PNG, dark YouTube card + SVG play + red bar) | Consistent `24px` radius, native font stack, CSS shadow. |
| **`ui_notion`** | `V3` | `render_shot.py --type notion_checklist` (transparent PNG, `#191919` Notion card, progressive `visible_count`) | Reveal rows sequentially synced to VO (`pop.wav` per row). |
| **`split_arrow`** | `V2`/`V3` | `render_shot.py --type split_arrow` (transparent PNG, two cards connected by curved SVG arrow) | Great for cause/effect or *Before → After* beats. |
| **`webpage_snap`** | `V3` | `tools/visuals/snap.py --url "<url>"` (`1920x1080` real browser screenshot) | Scale to `~75%` on `V3` with `drop_shadow` over `V1`. |

## 2. Cut & Stagger Cadence
- **Visual Beat Cadence**: `1.0–2.5s` per scene, with **`0.16–0.5s` micro-beats** inside scenes using staggered layers (`V2` base → `V3` meme/UI → `V4` additive words/caption → `V5` Red `X`).
- **Literal Visualization**: Avoid abstract floating text when a concrete reaction meme, UI card, or `split_arrow` can ground the concept.
