---
name: editing-shots
description: Reusable visual shot & full-stage scene library for faceless YouTube editing (8 scene types, custom scene SVGs via render_scene.py, word-by-word additive text, strict 2-color text punches, 60-65% centered meme cutaways, 35% inset reactions, real book covers, stat counters, red X slams). Use during /edit before collecting or generating any batch visuals.
---

# Editing Shots & Scene Library (`editing-shots`)

> **Core Rule**: Think in **small, unified, full-stage scenes (`1.5–4s`)** (`docs/scene-architecture.md`), never a rigid 2-column split (`character left | text/meme right`) and never expression-only sample poses. Every foreground shot is a **transparent PNG** (`tools/visuals/render_scene.py` or `tools/visuals/render_shot.py`) or a **real/cropped asset** placed on `V2`–`V5` over the textured `V1` brand canvas.

## 1. Expanded Scene Library (`library/scenes/`)

Browse all previews in `library/_catalog_sheet.png`, full specs in `docs/editing-foundation.md`, or query via `.venv/bin/python tools/visuals/library_tool.py list`.

| Scene Type | Key Style Variants (inside `library/scenes/<type>/<style>/`) |
| :--- | :--- |
| **`stick_scene`** | `environment_room`, `metaphor_action`, `mirror_self`, `crowd_audience`, `pov_hand_closeup` |
| **`dialogue_scene`** | `thought_bubble_clash`, `presenter_whiteboard`, `mentor_helper` |
| **`diagram_scene`** | `equation_compare`, `additive_bracket_list`, `additive_icon_grid`, `annotated_board_walkthrough`, `area_highlight_curve`, `blurred_box_zoom`, `capacity_battery_meter`, `chart_or_pie`, `conspiracy_board`, `drawn_calendar_grid`, `drawn_cycle_loop`, `drawn_pyramid_zones`, `dual_zoom_split_board`, `glitch_chart_reveal`, `hub_and_spokes`, `icon_counter_compare`, `network_constellation`, `perspective_carousel`, `podium_ranking`, `study_bar_chart`, `sweet_spot_trio`, `timeline_steps` |
| **`inset_reaction`** | `shrug_plus_float`, `presenter_plus_card`, `thought_bubble_meme`, `ken_burns_archival`, `screen_recording_zoom`, `editorial_split_card`, `gaze_cone_markup`, `headline_stack_blur`, `layered_cutout_stage`, `live_video_markup`, `trio_cutout_eye_bar` |
| **`meme_cutaway`** | `centered_framed`, `blurred_broll_overlay`, `dark_caption_meme`, `labeled_meme` |
| **`text_punch`** | `blunt_center`, `additive_word_build`, `kinetic_color_block`, `sticky_header_stage`, `callout_pointer` |
| **`chapter_card`** | `hero_prop_card`, `signpost_card`, `held_sign_card`, `minimal_text_card`, `lock_reveal_card` |
| **`red_x_slam`** | `slam_over_scene`, `strikethrough_text`, `thought_bubble_crossed` |
| **`paper_desk`** | `bar_multiplier`, `filmstrip_waveform`, `index_card_hero`, `quadrant_progress_board`, `range_spectrum`, `taped_cards_compare` |
| **`editorial_reference`** | `split_card_reference`, `rapid_photo_burst`, `clip_callout_arrows`, `study_paper_highlight` |

---

## 2. Shot & Scene Tools (`tools/visuals/`)

| Shot Type | Track | Rendering / Sourcing Method | Rules |
| :--- | :--- | :--- | :--- |
| **`library_tool.py`** | `V2`–`V5` | `library_tool.py compose <type>/<style> --theme stick_cream --out <out.png>` | Composes `library/scenes/` templates + `library/props/` (`{{prop:cat/name@x,y,s}}`) into `1920x1080` PNGs. |
| **`scene_svg`** | `V2` | `render_scene.py --svg <path.svg> --theme stick_cream` (`960x540` → `1920x1080` transparent PNG) | Supports `--theme` tokens & `{{prop:...}}` embedding; inspect 1 rendered PNG via `read_file` before placing. |
| **`canvas`** | `V1` | `render_shot.py --type canvas` (e.g. `#FAF9F0` + subtle `2–3%` paper grain, or `grid: true`) | Continuous `0.0s → end` background track; never flat dead solid. |
| **`text_punch`** | `V4` | `render_shot.py --type text_punch` (transparent PNG, strictly 2 colors: e.g. `#111111` + `#8B1A1A` or `#EF4444`) | `1–5` words max per beat; supports `*accent*`, `strike: true`, `handwritten: true/false`, and `shadow: true` (for white overlay text directly over dark `meme_full` frames). |
| **`additive_text`** | `V4` | `render_shot.py --type additive_text` (chained `text_punch` frames) | Builds word-by-word synced to `words_tight.json` (`0.16–0.4s` per step); strictly 2 text colors. |
| **`meme_gif` / `meme_card` / `meme_full`** | `V3` | Real curated meme MP4/PNG/JPG (stored strictly in global `assets/memes/`): centered card (`58–68%` height) on `V1` cream canvas with FilmCraft `drop_shadow`, or full-bleed cover (`100%` 1920x1080) | Calculate `scale = (target_pct * 1080 / native_h) * 100` (or cover-fill `(max(1920/w, 1080/h))*100` for `meme_full`); disable meme audio (`audio: false`). |
| **`meme_caption`** | `V4` | `render_shot.py --type text_punch` positioned at `[960, 895]` (or below inset) | `2–4` words max, popping in `+0.3s` after the meme. |
| **`red_x`** | `V5` | `render_shot.py --type red_x` (transparent bold hand-drawn `#EF4444` X overlay) | Slams directly over the rejected `V2`/`V3` subject (`+0.35–0.6s` after base). |
| **`stat_counter`** | `V3`/`V4` | `render_shot.py --type stat_counter` (outputs escalating counter PNGs e.g. `10 → 100 → 200`) | Great for numbers, money, or escalating scores. |
| **`book_cover`** | `V3` | `render_shot.py --type book_cover` (fetches real cover via Open Library + CSS shadow) | Use only when a book is explicitly cited; zero corner badges. |
| **`split_arrow`** | `V2`/`V3` | `render_shot.py --type split_arrow` (transparent PNG, two cards + curved SVG arrow) | Great for quick cause/effect or *Before → After* beats. |
| **`webpage_snap`** | `V3` | `tools/visuals/snap.py --url "<url>"` (`1920x1080` real browser screenshot) | Scale to `100%` full-bleed on `V3` with subtle smooth zoom-in (`100% → 110%`). |
| **`stock_media.py`** | `V2`/`V3` | `.venv/bin/python tools/visuals/stock_media.py "<query>" --burst 3 --slug <name>` | Zero-key Openverse + Wikimedia photo/burst fetcher into global `assets/refs/` + contact sheet preview. |
| **`clip_cut.py`** | `V2`/`V3` | `clip_cut.py search "<query>"` → `clip_cut.py cut --url "<yt>" --start 0:42 --end 0:46 --slug <name>` | Cuts short 1–8s fair-use movie/interview clips via `yt-dlp --download-sections` + `ffmpeg` auto black-bar crop into global `assets/clips/`. |
| **`capture_ui.py`** | `V3` | `capture_ui.py --url "<url>" --highlight "<phrase>" --blur-surround --slug <name>` | Captures crisp live study/article/UI screenshots into `assets/refs/` with DOM-injected emerald/crimson highlighter & subtle surround blur. Place at `100%` full-bleed on `V3` (no cream border) with smooth zoom-in (`100% → 110%`) centered on the highlight. |
| **`align_text.py`** | `V4` | `align_text.py --words audio/words_tight.json --phrase "..." --style additive\|scatter\|flash` | Locks PNG builds (`additive` 1-word-at-a-time centered build, `scatter`, `flash`) directly to exact spoken word timestamps in `#111111` + `#8B1A1A`/`#EF4444` and writes `<stem>_cue.json`. Required for `kinetic_color_block` over `V1` cream (no blue backgrounds). |
| **`render_shot` charts/editorial** | `V1`–`V5` | `render_shot.py --type split_card\|drawn_pyramid\|drawn_cycle\|drawn_calendar\|study_bar_chart\|clip_overlay\|battery_meter\|trio_cards\|lock_chapter\|kinetic_block\|headline_stack` | Parametric 1920x1080 split mood cards (`cream/dark` — zero blue/navy backgrounds), editorial calendars (`--type drawn_calendar` w/ `"progressive": true` beat stamps), study bar charts, progressive battery threshold meters (`--type battery_meter` w/ `"steps"`), sweet-spot trios, lock-reveal chapters, headline stacks, and red dashed clip callout overlays. |

## 3. Hand-Drawn Stick-Man SVG Preset (for Paper + Ink Channels)
- ViewBox `0 0 960 540` (`render_scene.py` outputs `1920x1080` transparent PNG at `2x` scale).
- Include `<filter id="handDrawn">` (`feTurbulence baseFrequency="0.032" numOctaves="2" seed="7"` + `feDisplacementMap scale="1.8"`).
- Palette: `#111111` ink (`stroke-width="4–5"`), `#5B4B8A` purple accents/labels, `#EF4444` warning/red-X accents, `#F59E0B` warm glow/sun accents. Zero `drop_shadow` on `V2` ink scenes.
- **Liveness Default**: Hold steady clean scene PNGs per beat (`1.5–4s`) with FilmCraft `motion` drift (`100 → 104`); never use `0.25–0.35s` frame-boil/blink loops or rapid 1-second facial expression swaps.
