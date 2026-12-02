---
name: editing-motion
description: FilmCraft 5-layer staggered timeline architecture (V1-V5), camera/scale/shake/slide/takeover keyframe recipes, and 60% framed meme sizing. Use during /edit when assembling sequences in FilmCraft.
---

# Editing Motion & FilmCraft Layering (`editing-motion`)

## 1. Standard 5-Layer Timeline Architecture (`video: 5, audio: 3`)
Separate background, base scene, subject/memes, text/captions, and markup overlays so each layer enters on its own beat (`0.0s → +0.3s → +0.7s`) instead of cutting flat images:

| Track | Role | Content & Timing |
| :--- | :--- | :--- |
| **`V1`** | **Textured Brand Canvas** | `00_canvas.png` (`#FAF9F0` + paper grain) spanning `0.0s → end`. |
| **`V2`** | **Base Scene / Backdrop / Left Anchor** | Persistent left-side anchor (`x ≈ 520`), blurred B-roll backdrop, or base prop (`0.0s`). |
| **`V3`** | **Subject / `60%` Memes / UI / Books** | `60%` framed reaction MP4s (`drop_shadow`), UI cards, real book covers, right-side swapping cards (`x ≈ 1340`). |
| **`V4`** | **Additive Text / Labels / Captions** | Word-by-word `additive_text` (`0.16–0.4s` steps), `text_punch`, and `meme_caption` underlays (`+0.3–0.6s`). |
| **`V5`** | **Markup & Impact Overlays** | Hand-drawn `red_x` slam (`+0.4–0.8s`), chapter resets, and accent callouts. |
| **`A1`** | **Primary Voiceover** | `audio/voice_tight.wav` at `0.0s` (`-14 LUFS`). |
| **`A2`** | **Sound Effects (SFX)** | `pop.wav`, `whoosh.wav`, `thud.wav` synced to key layer entrances (~40–60% of cuts). |
| **`A3`** | **Background Music (BGM)** | Ducked to `-18dB` under VO; muted on blunt truth punches. |

## 2. FilmCraft Keyframe API Rule
- `effects.addKeyframe` takes `time` in **sequence ticks** (`clip_start_ticks + offset_ticks`, `1s = 254016000000` ticks).
- `effects.setKeyframe` takes `mediaTime` in **clip-local ticks** (`0`, `38102400000`, etc. — stay at least 1 frame inside clip end).
- Effect id: `"motion"` (`"scale"`, `"position"`, `"rotation"`, `"anchor"`).

## 3. Camera & Motion Recipes
1. **Snappy Zoom-In Pop** (`text_punch`, `ui_*`, `red_x`):
   - `0.00s` (`mediaTime: 0`): `scale = 88.0` → `0.15s` (`38102400000`): `scale = 102.0`.
2. **60% Framed Meme Push-In** (`meme_gif` on `V3`):
   - Apply `drop_shadow` effect on the clip.
   - Calculate `base_scale = (0.60 * 1080 / native_height) * 100`.
   - `0.00s`: `scale = base_scale` → 1 frame before end: `scale = base_scale + 6`.
3. **Slide-Up UI Takeover** (`Fdc1E0VjbZc` dark Notion / full-screen card):
   - `0.00s`: `position = [960, 1520]` → `0.25s` (`63504000000`): `position = [960, 540]`.
4. **Persistent Left Anchor + Right Swap** (`hCSHuvDejGA` pattern):
   - Keep `V2` anchor stationary on left (`position = [520, 540]`) for `2.5–4.0s` while `V3` swaps 2–3 memes/cards on right (`position = [1320, 540]`) every `0.8–1.2s`.
5. **3-Beat Staggered Reveal** (`MGXwxwYMgfU` pattern):
   - `0.0s` (`V2`/`V3`): Base subject/card → `+0.4s` (`V4`): `meme_caption` or label → `+0.8s` (`V5`): `red_x` slam + `thud.wav`.
6. **2-Step Jump-Cut Zoom** (`8atK0pF4oJY`): Hard cut from `100%` to `135–145%` on the emotional punch word.
7. **Impact Shake**: Rapid `position` keyframes (`±12px` X/Y every `2` frames over `0.25s`) on failure/shock hits.
