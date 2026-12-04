# Faceless YouTube Editing Foundation (`docs/editing-foundation.md`)

> Clean reference foundation synthesized from **14+ studied YouTube videos** (`MGXwxwYMgfU`, `bB6sNC0-e1k`, `KyxYdicOzTg`, `ex1YT5C5Fvw`, `hCSHuvDejGA`, `Qg1nFGl-YZc`, `8atK0pF4oJY`, `BEOGncyhwNo`, `M_1IGXSQX_g`, `Fdc1E0VjbZc`, `2sHqutl8Pmk`, `fyKwMeAQpnc`, `0p_881Nwoo4`, `ZrNhJ5YtUdg`, `ciAywjey0cY`), `r/NewTubers` faceless editing consensus, GitHub component-registry patterns, and verified FilmCraft MCP capabilities.

---

## 1. How Reference Videos Are Studied (Image Frames vs. Video)

| Method | What It Reads | Best For |
| :--- | :--- | :--- |
| **`tools/yt.py watch` (Default)** | Extracts `<=480p` `video.mp4` + static JPG frames every `2s` (`fps=1/2`) packed into `4x3` `sheets/sheet_*.jpg` + `transcript.txt`. | Auditing **scene composition, layout, props, colors, text placement, additive layering, and cut cadence**. |
| **`read_file` on `.mp4` / `--every 0.5`** | Reads short `.mp4` slices or sub-second frame strips. | Auditing **sub-second easing curves (`0.15s`), camera shakes, and flash/blur transition bridges**. |

---

## 2. The 4-Pillar Editing Vocabulary

### Pillar A — Timeline & Layering
- **Track Stack (`V1–V5` / `A1–A3`)**: Vertical render order where higher numbers sit in front:
  - `V1`: Textured base canvas (`00_canvas.png`, `#FAF9F0` + grain — never flat dead solid).
  - `V2`: Full-stage custom scene (`stick_scene`, `dialogue_scene`, `diagram_scene` base) or blurred B-roll backdrop.
  - `V3`: Centered meme cutaways (`60–65%`), inset photos/UI/archival cards (`30–60%`), book covers, or diagram connectors.
  - `V4`: Text layers (centered `text_punch`, word-by-word `additive_text`, `meme_caption`, scene prop labels).
  - `V5`: Markup & impact overlays (`red_x` slam, strikethroughs, optional `Screen`-blend light leaks/dust).
  - `A1`: Master tightened voiceover (`voice_tight.wav`, `-14 LUFS`).
  - `A2`: Sound effects (`pop.wav`, `whoosh.wav`, `thud.wav`).
  - `A3`: Background music (ducked `-18dB` to `-22dB`, muted on truth punches).
- **Additive Layering**: Revealing one layer at a time (`0.0s` base → `+0.35s` label/arrow → `+0.7s` Red `X`) instead of slamming everything in one static cut.
- **Compound Clip**: Grouping overlay + mask + drop shadow into one movable unit (`BEOGncyhwNo`).

### Pillar B — Motion & Keyframes
- **Keyframe**: A pinned value (`scale`, `position`, `blurriness`, `brightness`) at a timestamp (`effects.setParam(..., keyframe: true, time: seq_ticks)`).
- **Cubic Ease (`easeOut` / `bezier`)**: Non-linear acceleration/deceleration so entrances start fast and settle smoothly (`effects.setInterpolation(..., interpolation: "easeOut")`; never leave pop-ins linear).
- **Sensei Finzar Overshoot Pop (`70% → 110% → 100%`)**: Start at `70%`, hit `110%` at `~0.23s`, settle at `100%` at `~0.39s` (`ciAywjey0cY`).
- **Gentle Scale Drift**: Slow continuous zoom (`98 → 103` or `100 → 106`) across steady `2–4s` scenes (`gentle_bezier_drift`).
- **Digital Shot Sizes & Virtual Camera**:
  - **Wide / Establishing**: Full room, ecosystem, or multi-step diagram (`960x540` canvas).
  - **Medium**: Two-figure dialogue or single character + prop interaction.
  - **Macro / Insert / Dolly-In**: Zooming tight (`100 → 145%`) onto a phone screen, UI button, clock, or blurred flowchart box (`blurred_box_zoom`).
  - **Jump-Cut Zoom**: Instant cut to `125–140%` on an emotional punch word.
- **Focal-Point Continuity**: Keep the primary eye target in a consistent visual zone across cuts so viewers' eyes don't dart randomly (`ciAywjey0cY`).

### Pillar C — Framing & Effects
- **Rounded Mask + Feathered Drop Shadow**: `rounded_crop` (`radius: 28–40`) + `drop_shadow` (`opacity: 45, softness: 20, distance: 8`) on `V3` memes, UI snaps, and archival cards so overlays float cleanly (`BEOGncyhwNo`). *Zero `drop_shadow` on `V2` hand-drawn ink lines.*
- **Blur-to-Crisp Pop (`gaussian_blur`)**: `blurriness: 22 → 0` over `0.15s` paired with `scale` pop-in.
- **Blurred B-Roll Backdrop**: Static `gaussian_blur` (`blurriness: 28–35`) on full-bleed `V2` footage behind sharp `V3`/`V4` UI and text (`hCSHuvDejGA`).
- **Directional-Blur Pop (`directional_blur`)**: `length: 35 → 0` over `0.15s` (`direction: 0` or `90`) on slide-ins, `diagram_scene`, and `meme_cutaway` entrances.
- **Vibration-Flash Bridge**: First `3–4` frames (`0.12s`) of a major chapter/topic cut combining `brightness_contrast` (`brightness: 65 → 0`), `directional_blur` (`30 → 0`), and `camera_shake` (`amount: 18 → 0`) + `whoosh.wav` (`BEOGncyhwNo`).
- **Spotlight / Edge Vignette (`lumetri`)**: Subtle `-0.8` edge falloff on light canvases to pull focus inward, or `-2.0` on night/introspection beats (`8atK0pF4oJY`).
- **Graphic Match**: Continuity cut where a shape/prop in Scene A becomes the matching shape in Scene B.

### Pillar D — Pacing & Audio
- **Rule of 3–5 Seconds (Pattern Interrupt)**: Visual or audio shift every `1.5–4s` (new prop, additive label, meme cutaway, or zoom).
- **Intentional Space (Breathing Room)**: Never strip every millisecond of pause if doing so flattens storytelling weight (`ciAywjey0cY`).
- **3 Roles of Text** (`ciAywjey0cY`): (1) **Selective Captions** (only important emphasis phrases, never every filler word), (2) **Center Text** (`text_punch` for blunt truths), (3) **Scene Text** (labels attached inside rooms/props/diagrams).
- **J-Cut / L-Cut**: Incoming SFX/audio starts `~0.15s` before the cut (`J-cut`), or outgoing tone lingers slightly after (`L-cut`).
- **SFX Density (`40–60%` of cuts)**: `pop.wav` (props/labels/UI), `whoosh.wav` (transitions/memes/chapters), `thud.wav` (blunt truths/Red `X` slams).
- **BGM Ducking & Truth-Punch Mute**: `-18dB` to `-22dB` under `-14 LUFS` VO; cut silent on blunt contrarian lines.

---

## 3. Complete 10 Scene Types × 68 Styles Matrix (Across All 4 Pillars)

> Browse visual previews in `library/_catalog_sheet.png`, run `.venv/bin/python tools/visuals/library_tool.py list`, or see [`docs/scene-architecture.md`](scene-architecture.md) for the complete 10-type × 68-style directory.

### 1. `stick_scene` — Full-Stage Character + Environment / Metaphor
*Replaces static expression-only poses. Hold steady per beat (`1.5–4s`, zero `0.35s` boil/blink jitter).*

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`environment_room`** | `V1` canvas → `V2` room+char SVG (`[960,540]`) → `V4` room label (`+0.4s`) | `gentle_bezier_drift` (`98 → 103`) or dolly into clock/phone | Zero `V2` shadow; optional `lumetri` vignette (`-2.0` at night) | `2–4s` beat; `pop.wav` on label/clock change |
| **`metaphor_action`** | `V1` → `V2` literal action SVG (bleachers/field, stairs, weight) | `gentle_bezier_drift` (`98 → 103`) | Zero `V2` shadow; clean whitespace around metaphor | `2–4s` beat; `whoosh.wav` on scene enter |
| **`mirror_self`** | `V1` → `V2` char + mirror SVG → `V4` reflection quote (`+0.45s`) | Slow push-in (`100 → 105`, `bezier`) toward reflection | Optional subtle `lumetri` edge vignette (`-1.2`) | `2.5–4s`; `thud.wav` when reflection text hits |
| **`crowd_audience`** | `V1` → `V2` speaker + 3–4 figures SVG → `V4` callout | `gentle_bezier_drift` (`98 → 102`) | Wide establishing frame (`[960,540]`) | `2–3.5s`; `pop.wav` on callout |

### 2. `dialogue_scene` — Multi-Character / Presenter Interaction

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`thought_bubble_clash`** | `V1` → `V2` 2 figures → `V3/V4` alternating bubbles (`0.0s`, `+0.9s`) | `cubic_ease_out` pop (`88 → 100`) on Bubble B | Clean `#FAF9F0` cloud fill (`stroke={{ink}}`) | `2.5–4.5s`; `pop.wav` per bubble |
| **`presenter_whiteboard`** | `V1` → `V2` char w/ stick + board → `V4` board text (`+0.35s`) | `cubic_ease_out` (`94 → 100`) on board text | Crisp 2-color text inside board | `2–4s`; `pop.wav` at `+0.35s` |
| **`mentor_helper`** | `V1` → `V2` calm figure handing tool/prop to stressed figure | `gentle_bezier_drift` (`98 → 102`) | Symmetrical `[680]` vs `[1240]` balance | `2–3.5s`; `whoosh.wav` on enter |

### 3. `diagram_scene` — Equations, Lists, Charts & Flows

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`equation_compare`** | `V1` → `V2` left box → `V3` `=/≠` (`+0.35s`) → `V4` right box (`+0.7s`) | `cubic_ease_out` pop per term (`88 → 102`) | `#5B4B8A` / `#EF4444` operator accent | `2.5–4s`; `pop.wav` + `thud.wav` on right term |
| **`additive_bracket_list`** | `V1` → `V2` rows → `V3` vertical bracket (`+0.6s`) → `V4` `= total` (`+1.0s`) | Sequential `cubic_ease_out` reveals | `#EF4444` bracket & summary accent | `3–5s`; `pop.wav` on rows/bracket, `thud.wav` on total |
| **`chart_or_pie`** | `V1` → `V2` axes + curve/pie SVG (`[960,540]`) | `gentle_bezier_drift` (`98 → 103`) or `directional_blur_pop` | Accent curve (`#EF4444` drop / `#5B4B8A` rise) | `2–3.5s`; `whoosh.wav` on enter |
| **`hub_and_spokes`** | `V1` → `V2` hub prop → `V3` arrows (`+0.4s`) → `V4` 3 outcomes (`+0.8s`) | `cubic_ease_out` (`88 → 100`) on radiating labels | Clean purple/red arrows (`stroke-width: 4`) | `2.5–4s`; `pop.wav` per spoke wave |
| **`timeline_steps`** | `V1` → `V2` Card 1 → `V3` Card 2 (`+0.4s`) → `V4` Card 3 (`+0.8s`) | `overshoot_pop` (`70→110→100`) on final urgent card | Highlight final card border/text in `#EF4444` | `2.5–4s`; `pop.wav` → `pop.wav` → `thud.wav` |
| **`blurred_box_zoom`** | `V1` → `V2` blurred flowchart (`blur: 14`) → `V3` sharp zoomed box (`+0.35s`) | `dolly_zoom` (`100 → 145`, `easeOut`) onto target box | `gaussian_blur` (`22 → 0` pop) + `drop_shadow` on target | `2.5–4s`; `whoosh.wav` zoom + `pop.wav` snap |

### 4. `inset_reaction` — Unified Reaction / Archival / UI Framing

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`shrug_plus_float`** | `V1` → `V2` shrugging char (`x≈740`) → `V3` 35% inset (`[1230,355]`) → `V4` cap | `cubic_ease_out` pop (`88 → 100`) on inset | `rounded_crop` (`24`) + `drop_shadow` on `V3` | `1.5–3s`; `pop.wav` at `+0.25s` |
| **`presenter_plus_card`** | `V1` → `V2` pointer char (`x≈680`) → `V3` 45% photo/book (`[1280,460]`) → `V4` label | `cubic_ease_out` + `blur_to_crisp_pop` | `rounded_crop` + `drop_shadow` (`opacity: 45`) | `2–4s`; `pop.wav` at `+0.25s` |
| **`thought_bubble_meme`** | `V1` → `V2` thinker (`x≈1240`) + cloud → `V3` 34% meme inside cloud (`[780,310]`) | `cubic_ease_out` pop inside cloud | `rounded_crop` + `drop_shadow`, `audio: false` | `2–3.5s`; `pop.wav` at `+0.3s` |
| **`ken_burns_archival`** | `V1` → `V2` blurred doc BG (`blur: 28`) → `V3` 60% clipping (`[960,480]`) → `V4` cite | Smooth `scale_drift` (`100 → 108`, `bezier`) | `rounded_crop` + `drop_shadow` + highlight box | `2.5–4.5s`; `whoosh.wav` on enter |
| **`screen_recording_zoom`** | `V1` → `V3` 72% UI capture (`[960,540]`) → `V4` click ring/callout (`+0.45s`) | `smart_zoom` (`100 → 145`, `easeOut`) to button | `rounded_crop` (`28`) + `drop_shadow` | `2–4s`; `pop.wav` on click highlight |

### 5. `meme_cutaway` — Full-Focus Reaction / B-Roll Cutaway
*Never leave a stickman lingering awkwardly beside a full meme.*

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`centered_framed`** | `V1` → `V3` 62% centered meme MP4 (`[960,470]`) → `V4` caption (`[960,895]`) | `scale_drift` (`base → base + 6`, `easeOut`), `audio: false` | `rounded_crop` (`32`) + `drop_shadow` (`softness: 20`) | `1.5–3.5s`; `whoosh.wav` on enter; mute BGM on punch |
| **`blurred_broll_overlay`** | `V1` → `V2` full-bleed B-roll (`blur: 30`) → `V4` sharp text (`[960,540]`) | `overshoot_pop` (`70→110→100`) on `V4` text | `gaussian_blur` (`30`) on `V2` + crisp high-contrast `V4` | `2–4s`; `whoosh.wav` or `thud.wav` on text |
| **`labeled_meme`** | `V1` → `V3` 65% meme (`[960,520]`) → `V4` floating role tags (`+0.35s`) | `cubic_ease_out` pop on tags | `rounded_crop` + `drop_shadow` + clean `#FAF9F0` tag pills | `2–3.5s`; `pop.wav` at `+0.35s` |

### 6. `text_punch` — Typography & Question Hooks

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`blunt_center`** | `V1` → `V4` 1–4 word strict 2-color punch (`[960,540]`) | `overshoot_pop` (`70→110→100`) or `92→102` (`easeOut`) | `blur_to_crisp_pop` (`gaussian_blur 22 → 0`, `0.15s`) | `1.0–2.2s`; `thud.wav` + **BGM mute** |
| **`additive_word_build`** | `V1` → `V4` sequential PNGs (`01a → 01b → 01c`) synced to `words_tight.json` | Hard cuts on word starts; `92→104` pop on final accent word | Handwritten `Marker Felt`, 2 colors (`#111111` + `#EF4444`) | `0.18–0.55s` steps; `thud.wav` on final word |
| **`sticky_header_stage`** | `V1` → `V4` top-center header (`[960,130]`) + `V2` swapping mini scenes (`[960,620]`) | `cubic_ease_out` on header enter; scenes swap below | Underline rule (`#5B4B8A`) separating header from stage | `4–8s` container (2–3 swaps inside); `pop.wav` |
| **`callout_pointer`** | `V1` → `V2` peeking/pointing char + bold question SVG (`[960,540]`) | `cubic_ease_out` (`94 → 102`) | Clean `#5B4B8A` / `#EF4444` question typography | `1.5–2.5s`; `pop.wav` on enter |

### 7. `chapter_card` — Topic Resets & Structural Breaks

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`hero_prop_card`** | `V1` → `V2/V4` Chapter top (`y≈230`) + custom SVG prop (`y≈530`) + sub (`y≈840`) | `overshoot_pop` (`70→110→100`) on hero prop | **`vibration_flash_bridge`** (`0.12s` flash+blur+shake) into card | `1.8–3.0s`; `whoosh.wav` + brief pause |
| **`signpost_card`** | `V1` → `V2` character beside 2-arrow signpost (`[960,540]`) | `directional_blur_pop` (`0.15s`, `easeOut`) | Clean `#FAF9F0` arrow labels | `2.0–3.0s`; `whoosh.wav` |
| **`held_sign_card`** | `V1` → `V2` character holding overhead chapter placard (`[960,540]`) | `cubic_ease_out` (`92 → 100`) | Bold crisp title inside sign | `2.0–3.0s`; `pop.wav` |
| **`minimal_text_card`** | `V1` → `V4` centered title + subtitle (`[960,540]`) | `overshoot_pop` or `blur_to_crisp_pop` | **`vibration_flash_bridge`** on entry | `1.5–2.5s`; `whoosh.wav` |

### 8. `red_x_slam` — Rejections, Myths & Contrarian Strikes

| Style Variant | Timeline & Layering | Motion & Keyframes | Framing & Effects | Pacing & Audio |
| :--- | :--- | :--- | :--- | :--- |
| **`slam_over_scene`** | `V2/V3` rejected subject (`0.0s`) → `V5` giant `#EF4444` X directly over it (`+0.4s`) | `cubic_ease_out` (`84 → 104`, `0.12s`) + optional `camera_shake` (`0.15s`) | Hand-drawn `#EF4444` X (`red_x`) centered on subject | `1.2–2.5s`; `thud.wav` at `+0.4s` + **BGM mute** |
| **`strikethrough_text`** | `V4` belief phrase (`[960,540]`) → `V5` horizontal red marker slash (`+0.35s`) | Fast `directional_blur` wipe or `cubic_ease_out` pop | `#EF4444` 10px tilted stroke across phrase | `1.5–2.5s`; `thud.wav` at `+0.35s` |
| **`thought_bubble_crossed`** | `V1` → `V2` char + thought cloud w/ rejected icon → `V5` X inside bubble (`+0.45s`) | `cubic_ease_out` pop (`84 → 100`) on bubble X | `#EF4444` X sized strictly inside thought cloud | `2.0–3.5s`; `thud.wav` at `+0.45s` |

### 9. `paper_desk` — Tactile Paper Desk, Taped Cards & Progress Boards (`M_1IGXSQX_g`)
`quadrant_progress_board`, `index_card_hero`, `bar_multiplier`, `range_spectrum`, `taped_cards_compare`, `filmstrip_waveform` (plus `render_shot.py` support).

### 10. `editorial_reference` & Expanded Variants (`2sHqutl8Pmk`, `fyKwMeAQpnc`, `0p_881Nwoo4`, `ZrNhJ5YtUdg`)
- **`editorial_reference`**: `split_card_reference`, `rapid_photo_burst`, `clip_callout_arrows`, `study_paper_highlight`.
- **Additional new styles**: `pov_hand_closeup` (`stick_scene`); `additive_icon_grid`, `annotated_board_walkthrough`, `area_highlight_curve`, `capacity_battery_meter`, `conspiracy_board`, `drawn_calendar_grid`, `drawn_cycle_loop`, `drawn_pyramid_zones`, `dual_zoom_split_board`, `glitch_chart_reveal`, `icon_counter_compare`, `network_constellation`, `perspective_carousel`, `podium_ranking`, `study_bar_chart`, `sweet_spot_trio` (`diagram_scene`); `editorial_split_card`, `gaze_cone_markup`, `headline_stack_blur`, `layered_cutout_stage`, `live_video_markup`, `trio_cutout_eye_bar` (`inset_reaction`); `dark_caption_meme` (`meme_cutaway`); `kinetic_color_block` (`text_punch`); `lock_reveal_card` (`chapter_card`).
