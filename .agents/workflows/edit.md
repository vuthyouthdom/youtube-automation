---
description: Batched visual collection + live FilmCraft timeline assembly (30–40s per batch) with iterative corrections
---

# Phase 4: Batched Visuals & Timeline Editing (`/edit`)

> **Scope**: Combine visual collection/generation and timeline assembly into one **batch-by-batch loop (~30–40s per batch)** using **FilmCraft** (`filmcraft` MCP in live bridge mode) so every batch can be scrubbed and corrected live before moving to the next.

```
[1. Select Channel & Video] ──► [2. Full manifest.json (~30–40s batches)] ──► [3. Init FilmCraft + VO + BGM]
                                                                                          │
                                                                                          ▼
[5. Final Polish & Sheet = Edited] ◄── (All Batches Done) ── [4. Batch Loop: Collect Visuals → Assemble → Live Review/Fix]
```

---

## Step 1: Select Channel & Video & Load Editing Skills
1. Load the 4 workspace editing skills:
   - `.agents/skills/editing-shots/SKILL.md` (shot types, HTML/CSS Playwright renderer `tools/visuals/render_shot.py`, real book covers, textured `V1` canvas)
   - `.agents/skills/editing-motion/SKILL.md` (FilmCraft multi-track layout `V1`/`V2`/`V3`, Large Framed `80–85%` meme sizing, camera/scale/shake/slide recipes)
   - `.agents/skills/editing-effects/SKILL.md` (FilmCraft `drop_shadow`, `gaussian_blur`, `directional_blur`, `lumetri` vignette, incremental text, sequential checklists)
   - `.agents/skills/editing-sound/SKILL.md` (`A2` SFX mapping + `A3` ducked BGM)
2. Read `channels/<channel-slug>/BRAND.md` (Format/Resolution, Colors, Typography, Visual Archetype, BGM/SFX rules, Reference Channels, and **Section 8 Self-Learning Dated Rules**).
3. Select the target `<video-slug>` (`Status = Audio Ready` or `Editing` in Master Sheet `GOOGLE_SHEET_ID` from `.env` if configured, or folder with `script.md` + `audio/voice_tight.wav` + `audio/words_tight.json`).

---

## Step 2: Build Full `manifest.json` (~30–40s Batches)
1. If `visuals/manifest.json` does not exist yet (or needs refresh), run `manifest.py` (from the repository root):
   ```bash
   ROOT="$(pwd)"
   cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/visuals"
   "$ROOT/.venv/bin/python" \
     "$ROOT/tools/visuals/manifest.py" \
     --script ../script.md --words ../audio/words_tight.json --out manifest.json --batch-seconds 35
   ```
2. Route every scene's `source_type` in `manifest.json` using the **8 Full-Stage Scene Types** (`docs/scene-architecture.md`) and this source priority tree:
   1. **`asset`**: Exact character asset or reaction meme MP4 already exists in `channels/<slug>/assets/` (priority) or global `assets/` (fallback). Used for `meme_cutaway` (`60–65%` centered) and `inset_reaction` (`30–40%` tucked near gesture).
   2. **`scene_svg`**: Check `library/catalog.json` (`library_tool.py list/search`) and compose from `library/scenes/<type>/<style>/` + `library/props/` (`library_tool.py compose` or `render_scene.py --theme <theme>`) into `1920x1080` transparent PNGs. **Always inspect rendered scene PNGs via `read_file` before placing.**
   3. **`programmatic`**: Handwritten/clean `text_punch`, `additive_text`, `stat_counter`, `book_cover`, `red_x`, or `split_arrow` → render via `tools/visuals/render_shot.py` in `BRAND.md` hex colors (`1920x1080`). *(Never use AI image gen for text/numbers.)*
   4. **`screenshot`**: Real webpage, article, tweet, or app UI → capture `1920x1080` via `tools/visuals/snap.py` (Playwright default) or `browser` subagent.
   5. **`archival`**: Real history, people, maps, or vintage footage → fetch via `tools/visuals/archival.py` (Wikimedia Commons / NASA; skip CC-NC) and log attribution in `visuals/credits.md`.
   6. **`ai_image`**: Custom 2D illustration/scene → generate `16:9` via `image-generator` subagent using `BRAND.md` Style DNA. **Skip `ai_image` if `BRAND.md` bans AI illustrations** — route to `scene_svg`, `programmatic`, or `asset` instead.
   7. **`motion_card`**: Pure kinetic text/callout scene (`text_punch` centered at `[960, 540]`).
   8. **`manual`**: Proprietary screen recording or custom footage only the user has.
3. If `GOOGLE_SHEET_ID` is set in `.env`, update Master Google Sheet `Status` → **`Editing`** (if not already `Editing`).

---

## Step 3: Initialize FilmCraft Project (Once Per Video)
1. Ensure `FilmCraft.app` is open (`/Applications/FilmCraft.app`) and create/open the `1920x1080`, `30 fps` sequence (`video: 5, audio: 3`).
2. Render the continuous textured brand canvas (`render_shot.py --type canvas --spec '{"color":"#FAF9F0","grain":true}' --out visuals/00_canvas.png`) using `BRAND.md` hex color and place it on **`V1`** spanning `0.0s → end` of the voiceover.
3. Import `audio/voice_tight.wav` (plus `sfx/` and `bgm/` from `channels/<channel-slug>/assets/` or `assets/`) and place `voice_tight.wav` on **`A1`** at `0.0s` (with optional ducked BGM on **`A3`** at `-18dB`).

---

## Step 4: Batch Loop (~30–40s per Batch)
Process one `batch` at a time (`Batch 1`, `Batch 2`, ...), skipping batches already marked `done` in `manifest.json` so interrupted sessions resume cleanly:

1. **Collect / Generate Batch Visuals** (`visuals/<scene_id>_<slug>.<ext>`):
   - Execute only the current batch's scenes (`programmatic`, `screenshot`, `archival`, `asset`, or `manual`).
   - Run `check_visuals.py` or verify every non-`motion_card` file in the batch exists and is `1920x1080` (or valid aspect).
2. **Import & Assemble Batch in FilmCraft (5-Layer Staggered `V2`–`V5` + `A2`)**:
   - `media_import` the batch's newly created transparent PNGs / raw meme MP4s.
   - `command_batch` to place staggered layers on the timeline synced to `words_tight.json` (never force a rigid 2-column left-character/right-text split):
     - **`V2` (Full-Stage Scene / Backdrop / Base Term)**: Steady full-stage `scene_svg` (`stick_scene`, `dialogue_scene`, `diagram_scene`, zero `drop_shadow` on ink drawings) or blurred B-roll backdrop (`gaussian_blur`). No `0.25–0.35s` boil/blink frame loops.
     - **`V3` (Centered Memes / Insets / Props)**: Full-focus centered `60–65%` `meme_cutaway` MP4s (`[960, 470]`, `drop_shadow`, `audio: false`), `30–40%` `inset_reaction` photos (`drop_shadow`), real `book_cover`s, `stat_counter`, or diagram connectors.
     - **`V4` (Additive Text / Captions / Labels)**: Centered `text_punch` (`[960, 540]`), word-by-word `additive_text` (`0.16–0.4s` steps), centered `meme_caption` underlays (`[960, 895]`), and prop labels (`+0.3–0.6s`).
     - **`V5` (Markup & Impact Overlays)**: Hand-drawn `red_x` slam (`+0.35–0.6s`) centered directly over the rejected `V2`/`V3` subject.
     - **FilmCraft Motion & Effects**: Use `effects.setParam(..., keyframe: true, time: ticks)` for `motion.scale` drift (`98 → 103`), snappy pop-ins (`88 → 102`), `gaussian_blur` (`22 → 0`), `drop_shadow` on `V3`, and `lumetri` vignette on night/stuck beats per `editing-motion` & `editing-effects`.
     - **`A2` (SFX)**: Place `pop.wav`, `whoosh.wav`, `thud.wav` on ~40–60% of key cuts per `editing-sound`.
   - Save `.fcproj` and mark batch scenes `status: "assembled"` in `manifest.json`.
3. **Live Review & Correction Gate**:
   - Tell the user which batch is live on the FilmCraft timeline (e.g., `Batch 1: 0:00–0:36s, Scenes 01–10`) and ask them to scrub/preview it in `FilmCraft.app`.
   - **If the user requests corrections**:
     - Fix the visuals/timings/text **immediately** on the live FilmCraft timeline.
     - Immediately append a dated rule (`- **[YYYY-MM-DD]**: ...`) under `BRAND.md` Section 8 (**Self-Learning Rules**) so future batches don't repeat the mistake.
     - Re-confirm the batch before advancing.
   - **Once approved**: Mark the batch's scenes `status: "done"` in `manifest.json` and proceed to `Batch N+1`.

---

## Step 5: Final Polish & Sheet Update
1. Verify all batches in `manifest.json` are `done`, BGM ducks cleanly (`-18dB`, cut on blunt truth punches per `BRAND.md`), and export settings match `BRAND.md` (`3840x2160` 4K 60fps for VP09/AV1 codec forcing if configured).
2. If `GOOGLE_SHEET_ID` is set in `.env`, update Master Google Sheet (tab `<channel-slug>`) `Status` from `Editing` → **`Edited`**.
