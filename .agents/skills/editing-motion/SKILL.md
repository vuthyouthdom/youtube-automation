---
name: editing-motion
description: FilmCraft 5-layer staggered timeline architecture (V1-V5), full-stage scene framing, camera/scale/shake/slide/takeover keyframe recipes, and centered vs inset meme sizing. Use during /edit when assembling sequences in FilmCraft.
---

# Editing Motion & FilmCraft Layering (`editing-motion`)

## 1. Standard 5-Layer Timeline Architecture (`video: 5, audio: 3`)
Separate background, full-stage base scene, foreground memes/props, text/labels, and markup overlays so layers enter additively (`0.0s → +0.35s → +0.8s`) inside unified small scenes (`docs/scene-architecture.md` & `library/scenes/<type>/<style>/preset.json`) — **never force a rigid left-character / right-text 2-column split across a video**:

| Track | Role | Content & Timing |
| :--- | :--- | :--- |
| **`V1`** | **Textured Brand Canvas** | `00_canvas.png` (e.g. `#FAF9F0` + paper grain) spanning `0.0s → end`. |
| **`V2`** | **Full-Stage Scene / Backdrop / Base Term** | Steady full-stage `stick_scene`, `dialogue_scene`, `diagram_scene` base, or blurred B-roll backdrop (`0.0s`, zero `drop_shadow` on ink drawings). |
| **`V3`** | **Centered Memes / Insets / Props / Connectors** | Centered `60–65%` `meme_cutaway` MP4s (`[960, 470]`, `drop_shadow`, `audio: false`), `30–40%` `inset_reaction` photos (`drop_shadow`), real `book_cover`s, or diagram arrows. |
| **`V4`** | **Additive Text / Labels / Captions** | Centered `text_punch` (`[960, 540]`), `additive_text` / `align_text.py --style additive` 1-word-at-a-time builds (`#111111` + `#8B1A1A`/`#EF4444`), centered `meme_caption` underlays (`[960, 895]`), and prop labels (`+0.3–0.6s`). |
| **`V5`** | **Markup & Impact Overlays** | Hand-drawn `red_x` slam (`+0.35–0.6s`) centered directly over the rejected `V2`/`V3` subject. |
| **`A1`** | **Primary Voiceover** | Sequential Kokoro batch clips `audio/batches/b0N_tight.wav` placed at `offset_s` (`-14 LUFS` 2-pass; or legacy `voice_tight.wav` at `0.0s`). |
| **`A2`** | **Sound Effects (SFX)** | `pop.wav`, `whoosh.wav`, `thud.wav` synced to key layer entrances (~40–60% of cuts). |
| **`A3`** | **Background Music (BGM)** | Ducked to `-18dB` under VO; muted on blunt truth punches. |

## 2. FilmCraft Keyframe & Cubic Easing API Rule
- **Create / write keyframes** via `effects.setParam`: pass `keyframe: true` and `time` in **sequence ticks** (`clip_start_ticks + offset_ticks`, `1s = 254016000000` ticks).
- **Apply Cubic Ease (never leave pop-ins linear)**: call `effects.setInterpolation({"clip": id, "effect": "motion", "param": "scale", "mediaTime": 0, "interpolation": "easeOut"})` (or `"bezier"` + `effects.setKeyframe` `outInfluence: 0.75, inInfluence: 0.25`).
- `effects.setKeyframe` edits an *existing* keyframe (`mediaTime` in clip-local ticks); prefer `effects.setParam(..., keyframe: true, time: ...)` when adding new motion/blur keyframes.
- Effect id: `"motion"` (`"scale"`, `"position"`, `"rotation"`, `"anchor"`).

## 3. Camera & Motion Recipes
1. **Steady Scene Gentle Drift** (`stick_scene`, `dialogue_scene`, `diagram_scene` on `V2`):
   - Hold clean full-stage scene PNG steadily across the beat (`1.5–4s`) — **no `0.25–0.35s` 4-frame boil/blink jitter**.
   - Subtle `motion.scale` drift: `0.00s`: `scale = 98` → near end: `scale = 103` (or `100 → 118` + `position` shift on dramatic close-ups).
2. **Snappy Pop-In & Sensei Finzar Overshoot Pop** (`text_punch`, `red_x`, `chapter_card`, `book_cover`):
   - **Standard Cubic Pop**: `0.00s`: `scale = 88.0` → `+0.15s`: `scale = 102.0` (`easeOut`).
   - **Overshoot Pop (`overshoot_pop`)**: `0.00s`: `scale = 70` → `0.23s`: `scale = 110` → `0.39s`: `scale = 100` (`easeOut`).
   - **Focal-Point Continuity**: Anchor the primary focal point consistently across consecutive cuts (Rule of Thirds / Center-Point) and preserve intentional **Space / Breathing Room** on story beats (`ciAywjey0cY`).
3. **Full-Focus Centered Meme Card & Full-Bleed Meme Cutaway (`meme_cutaway` / `meme_full` on `V3`)**:
   - **Centered Meme Card** (`Fdc1E0VjbZc` / cream border): place centered at `[960, 540]` (or `[960, 470]` if `meme_caption` sits underneath) at `58–68%` height (`base_scale = (0.62 * 1080 / native_height) * 100`) with `drop_shadow` (and subtle `scale -> scale + 5` drift).
   - **Full-Bleed Meme & Study Screenshot (`meme_full` / `study_paper_highlight`)**: scale to full-bleed 16:9 cover `(max(1920/w, 1080/h))*100` (no cream border) so the reaction or Wikipedia/study screenshot fills 100% of the frame; for `study_paper_highlight`, apply a subtle smooth zoom-in (`100% → 110%`) centered on the highlighted text; for `meme_full`, optionally add bold white `text_punch` with `shadow: true` on `V4`.
4. **Inset Photo/Meme (`inset_reaction` on `V3`)**:
   - Place `V2` character slightly off-center (`x ≈ 740`) and tuck `V3` photo/meme (`30–40%` height, `drop_shadow`) right inside the gesture space (`x ≈ 1220, y ≈ 360`) so both read as one unified thought.
5. **Additive Beat Build (3-Step Layering)**:
   - `0.0s` (`V2`): Base scene → `+0.35–0.6s` (`V3`/`V4`): Prop, bubble, or caption → `+0.4–0.8s` (`V5`): `red_x` slam over the subject + `thud.wav`.
6. **2-Step Jump-Cut Zoom**: Hard cut from `100%` to `125–140%` focused on the subject on the emotional punch word.
7. **Impact Shake**: Rapid `position` keyframes (`±12px` X/Y every `2` frames over `0.25s`) on failure/shock hits.
