# Global Scene & Layer Architecture (`tools/watch/` Synthesis)

> Reference distilled from watched videos in `tools/watch/` (`MGXwxwYMgfU`, `bB6sNC0-e1k`, `KyxYdicOzTg`, `ex1YT5C5Fvw`, `hCSHuvDejGA`, `Qg1nFGl-YZc`, `8atK0pF4oJY`, `BEOGncyhwNo`, `M_1IGXSQX_g`, `Fdc1E0VjbZc`, `2sHqutl8Pmk`, `fyKwMeAQpnc`, `0p_881Nwoo4`, `ZrNhJ5YtUdg`) plus creator breakdowns (`ciAywjey0cY`, `Mi2lB3a8PCk`). Every video thinks in **small, unified, full-stage scenes (`1.5–4s`)** rather than a rigid 2-column split (`character left | text/meme right`). See [`docs/editing-foundation.md`](editing-foundation.md) for the complete 4-pillar taxonomy (**Timeline & Layering / Motion & Keyframes / Framing & Effects / Pacing & Audio**) across all 10 scene types × 68 style variants.

---

## 1. Benchmark Patterns (`tools/watch/`)

| Video ID | Visual Style | Core Pattern Observed |
| :--- | :--- | :--- |
| **`MGXwxwYMgfU`** | Hand-drawn stick-man scenes + inset memes | Zero fixed 2-column split. Each beat is a custom full-stage scene (stairs + flag, treasure chest, bed + clipboard, egg cracking, pool-float equation, couch + bottles, clown sign, armchair + TV). |
| **`bB6sNC0-e1k`** | Hand-drawn stick-man + science/brain props | Additive progressive scenes: emotion faces → clock → brain handshake → chemical spray → body red arrows → radiating arrows + small inset photo + purple label. |
| **`KyxYdicOzTg`** | Hand-drawn multi-character & metaphor scenes | Literal visual metaphors: heavy weight shield + messy browser tabs, upside-down trap, walking through road/phone, `23 mins` hourglass. |
| **`ex1YT5C5Fvw`** | Warm-paper stick-man scenes + dialogue bubbles | Environmental storytelling: desk + wall clock → thought-bubble shift → running with laptop → centered bold text punches → two-stickman thought-bubble dialogue → 6-arm multitasker + Red `X`. |
| **`hCSHuvDejGA`** | Glossy white cutout + dark crumpled/grid canvas | Mixed media: `IQ` escalation (`10 → 100 → 200`), blurred classroom backdrop + sharp foreground UI/character, full-frame meme cutaways, centered 1–3 word punches. |
| **`Qg1nFGl-YZc`** | Custom 2D illustrated character scenes | Full-scene illustrated storytelling: dark bedroom, boxing ring, KO stars, `30 DAY` streak bubble, `"SHAME"` ghost, whiteboard `"Yes he can"`, flipping calendar, 3-icon list. |
| **`8atK0pF4oJY`** | Atmospheric dark-room story + shadow figure | Environmental lighting + persistent props: moonlit window + glowing `5:00` clock → couch + blue phone glow (`DAY 1`) + shadow figure → desk lamp (`DAY 44`) → cracked mirror. |
| **`M_1IGXSQX_g`** | Tactile paper-desk & taped cards | Warm `#EDE7D9` paper desk with taped cards: 2×2 progress board + blue checkmarks, ruled `TRUE` index card, `4×` bar multiplier, range spectrum, filmstrip + waveform, annotated UI. |
| **`BEOGncyhwNo`** | Motion-graphic ranking & connection boards | Corkboard with red pushpins + red string (`conspiracy_board`), 3-tier purple pedestals (`podium_ranking`), and 3D-perspective step carousel (`perspective_carousel`). |
| **`Fdc1E0VjbZc`** | Pure meme + text rapid-cut | Alternates `text_punch` (`blunt_center`), `centered_framed` memes on cream, and darkened full-frame memes with bold white centered text (`dark_caption_meme`) — zero stickman. |
| **`2sHqutl8Pmk`** | Editorial typography & knowledge graph | Alternating solid editorial canvases (`kinetic_color_block`), split editorial cards (`editorial_split_card`), and glowing node-and-edge webs (`network_constellation`). |
| **`fyKwMeAQpnc`** | Hand-drawn illustrated explainer | Sequential icon grids (`additive_icon_grid`), extreme-vs-center cards (`sweet_spot_trio`), lock-reveal chapters (`lock_reveal_card`), battery meters (`capacity_battery_meter`), and POV hand close-ups (`pov_hand_closeup`). |
| **`0p_881Nwoo4`** | Annotated board & split-zoom | Centered board walkthroughs (`annotated_board_walkthrough`) and overview+zoomed detail crops (`dual_zoom_split_board`) with red vector arrows & circles. |
| **`ZrNhJ5YtUdg`** | 2.5D archival cutout & live video markup | Sequential cutout stages (`layered_cutout_stage`), headline stacks (`headline_stack_blur`), eye-bar trios (`trio_cutout_eye_bar`), gaze-cone rays (`gaze_cone_markup`), and glitch charts (`glitch_chart_reveal`). |

---

## 2. The 10 Universal Scene Types

| # | Scene Type | Framing & Position (`1920x1080`) | Layer Stack (`V1–V5` + `A2`) |
| :--- | :--- | :--- | :--- |
| **1** | **`stick_scene`** *(5 styles: `environment_room`, `metaphor_action`, `mirror_self`, `crowd_audience`, `pov_hand_closeup`)* | Centered / organic stage (`x ≈ 760–1160, y ≈ 540`) or first-person POV hand close-up | `V1` canvas → `V2` steady full-stage scene (character + environment/props) → `V3/V4` additive label/prop (`+0.3–0.6s`) + `pop.wav` |
| **2** | **`dialogue_scene`** *(3 styles: `thought_bubble_clash`, `presenter_whiteboard`, `mentor_helper`)* | Symmetrical 2-figure interaction (`x ≈ 680` & `1240`) | `V1` canvas → `V2` two-character scene → `V3/V4` alternating speech/thought bubbles (`+0.4s`, `+1.2s`) + `pop.wav` |
| **3** | **`diagram_scene`** *(22 styles: `equation_compare`, `additive_bracket_list`, `additive_icon_grid`, `annotated_board_walkthrough`, `area_highlight_curve`, `blurred_box_zoom`, `capacity_battery_meter`, `chart_or_pie`, `conspiracy_board`, `drawn_calendar_grid`, `drawn_cycle_loop`, `drawn_pyramid_zones`, `dual_zoom_split_board`, `glitch_chart_reveal`, `hub_and_spokes`, `icon_counter_compare`, `network_constellation`, `perspective_carousel`, `podium_ranking`, `study_bar_chart`, `sweet_spot_trio`, `timeline_steps`)* | Wide horizontal flow (`x = 360 → 1560`), boards, meters, grids, pedestals, or blurred focal boxes | `V1` canvas / blurred B-roll → `V2` base diagram / board / bars → `V3` highlights / arrows / strings (`+0.35s`) → `V4` right term / callout (`+0.8s`) + `pop.wav` / `whoosh.wav` |
| **4** | **`inset_reaction`** *(11 styles: `shrug_plus_float`, `presenter_plus_card`, `thought_bubble_meme`, `ken_burns_archival`, `screen_recording_zoom`, `editorial_split_card`, `layered_cutout_stage`, `live_video_markup`, `headline_stack_blur`, `trio_cutout_eye_bar`, `gaze_cone_markup`)* | Character/copy + `30–40%` card, 2.5D cutout stage, or live video with vector markup | `V1` canvas / live clip / archival room → `V2` expressive scene / cutouts → `V3` inset card / secondary cutout (`+0.3s`) → `V4/V5` markup rays / eye bar / caption |
| **5** | **`meme_cutaway`** *(4 styles: `centered_framed`, `blurred_broll_overlay`, `labeled_meme`, `dark_caption_meme`)* | **Full-focus centered** (`x = 960, y = 470–500`) at `60–65%` frame height or darkened full-frame + bold white text (zero lingering stickman) | `V1` canvas → `V3` centered meme MP4 (`drop_shadow`, gentle scale push-in) → `V4` optional `2–4` word caption (`[960, 895]`) + `whoosh.wav` |
| **6** | **`text_punch`** *(5 styles: `blunt_center`, `additive_word_build`, `sticky_header_stage`, `callout_pointer`, `kinetic_color_block`)* | **Centered** (`x = 960, y = 540`) on clean whitespace or alternating solid editorial color blocks | `V1` canvas → `V4` strict 2-color text punch (`0.15s` `gaussian_blur` `22 → 0` + scale `92 → 102`) + `thud.wav` on blunt truths |
| **7** | **`chapter_card`** *(5 styles: `hero_prop_card`, `signpost_card`, `held_sign_card`, `minimal_text_card`, `lock_reveal_card`)* | **Centered** (`x = 960`): Heading top (`y ≈ 230`) + custom hero prop (`y ≈ 530`) + subtitle (`y ≈ 840`) or lock-reveal | `V1` clean reset → `V2` custom hero prop SVG / blurred title → `V3/V4` padlock unlock + chapter title + subtitle + `whoosh.wav` |
| **8** | **`red_x_slam`** *(3 styles: `slam_over_scene`, `strikethrough_text`, `thought_bubble_crossed`)* | Giant `#EF4444` Red `X` slammed **directly over** the rejected object or scene | `V2/V3` rejected subject (`0.0s`) → `V5` Red `X` centered over subject (`+0.35–0.6s`, `84 → 104` over `0.12s`) + `thud.wav` |
| **9** | **`paper_desk`** *(6 styles: `quadrant_progress_board`, `index_card_hero`, `bar_multiplier`, `range_spectrum`, `taped_cards_compare`, `filmstrip_waveform`)* | Warm `#EDE7D9` paper desk with tilted taped cards, ruled index cards, bars, or filmstrip + waveform (`x = 960, y = 540`) | `V1` warm paper desk → `V2` taped cards / bars / filmstrip → `V3/V4` checkmarks, stamp tags, or callouts (`+0.3–0.45s`) + `pop.wav` / `thud.wav` |
| **10** | **`editorial_reference`** *(4 styles: `clip_callout_arrows`, `rapid_photo_burst`, `split_card_reference`, `study_paper_highlight`)* | Archival clips, rapid photo bursts, split reference cards, or highlighted study papers | `V1` canvas → `V2` study paper / archival burst / split card → `V4` callout arrows & highlight bars + `pop.wav` |

---

## 3. Global Character & Scene Rules

1. **Steady Per-Beat Scenes (Default)**: Hold clean full-stage scene/character PNGs steadily per beat (`1.5–4s`) with smooth FilmCraft `motion` scale/position drift (`100 → 104`). Do **not** cycle `0.25–0.35s` 4-frame boil/blink PNGs or swap facial expressions every second (creates a glitchy twitch).
2. **Custom Scene SVGs First**: Never restrict scenes to generic sample expression poses. Generate scene-specific SVGs (`tools/visuals/render_scene.py`, `960x540` viewBox → `1920x1080` transparent PNG) depicting the actual props, environment, and action.
3. **Hand-Drawn Stick-Man Preset** (for channels using `#FAF9F0` paper + stick figures):
   - `<filter id="handDrawn">` (`feTurbulence baseFrequency="0.032" numOctaves="2" seed="7"` + `feDisplacementMap scale="1.8"`).
   - `#111111` primary ink (`stroke-width="4–5"`), `#5B4B8A` purple labels/accents, `#EF4444` warning/red-X accents, `#F59E0B` warm glow/sunlight accents.
   - Zero `drop_shadow` on `V2` ink drawings so strokes sit directly on `#FAF9F0`.
