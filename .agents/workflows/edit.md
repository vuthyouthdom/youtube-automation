---
description: Batched visual collection + live FilmCraft timeline assembly (30–40s per batch) with iterative corrections
---

# Phase 4: Batched Visuals & Timeline Editing (`/edit`)

> **Scope**: Combine visual collection/generation and timeline assembly into one **batch-by-batch loop (~30–40s per batch)** using **FilmCraft** (`filmcraft` MCP in live bridge mode) so every batch can be scrubbed and corrected live before moving to the next.

```
[1. Select Channel & Video] ──► [2. manifest.json] ──► [2.5 Propose Visual/Meme Shopping List (User Gate)]
                                                                       │
                                                                       ▼
[5. Final Polish & Sheet] ◄── [4. Batch Loop (~30–40s): Assemble → Live Review] ◄── [3. Init FilmCraft + VO]
```

---

## Step 1: Select Channel & Video & Load Editing Skills
1. Load the 4 workspace editing skills:
   - `.agents/skills/editing-shots/SKILL.md` (shot types, HTML/CSS Playwright renderer `tools/visuals/render_shot.py`, real book covers, textured `V1` canvas)
   - `.agents/skills/editing-motion/SKILL.md` (FilmCraft multi-track layout `V1`/`V2`/`V3`, Large Framed `80–85%` meme sizing, camera/scale/shake/slide recipes)
   - `.agents/skills/editing-effects/SKILL.md` (FilmCraft `drop_shadow`, `gaussian_blur`, `directional_blur`, `lumetri` vignette, incremental text, sequential checklists)
   - `.agents/skills/editing-sound/SKILL.md` (`A2` SFX mapping + `A3` ducked BGM)
2. Read `channels/<channel-slug>/BRAND.md` (Format/Resolution, Colors, Typography, Visual Archetype, BGM/SFX rules, Reference Channels, and **Section 8 Self-Learning Dated Rules**).
3. Select the target `<video-slug>` (`Status = Audio Ready` or `Editing` in Master Sheet `GOOGLE_SHEET_ID` from `.env` if configured, or folder with `script.md` + `audio/batches/index.json` or legacy `audio/voice_tight.wav`).

---

## Step 2: Build Full `manifest.json` (~30–40s Batches)
1. If `visuals/manifest.json` does not exist yet (or needs refresh), run `manifest.py` (from the repository root):
   ```bash
   ROOT="$(pwd)"
   cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/visuals"
   "$ROOT/.venv/bin/python" \
     "$ROOT/tools/visuals/manifest.py" \
     --script ../script.md --batches-index ../audio/batches/index.json --preserve-existing --out manifest.json --batch-seconds 35
   ```
   *(If `audio/batches/index.json` does not exist yet on an unsplit script, run `tools/audio/batch_vo.py --script ../script.md --out-dir ../audio/batches` first, or fall back to `--words ../audio/words_tight.json` on legacy single-file audio videos.)*
2. Route every scene's `source_type` in `manifest.json` using the **8 Full-Stage Scene Types** (`docs/scene-architecture.md`) and this source priority tree:
   1. **`asset`**: Exact meme/photo/clip already exists in global `assets/memes/`, `assets/refs/`, or `assets/clips/` (check channel `assets/` first for SFX/BGM).
   2. **`scene_svg` / `drawn_graph`**: Check `library/catalog.json` (`library_tool.py list/search`) or render parametric diagrams (`split_card`, `drawn_pyramid`, `drawn_cycle`, `drawn_calendar`, `study_bar_chart`, `clip_overlay`) via `tools/visuals/render_shot.py`. **Always inspect rendered PNGs via `read_file` before placing.**
   3. **`programmatic` / `align_text`**: Clean `text_punch`, `additive_text`, `stat_counter`, `book_cover`, `red_x`, or audio-locked word builds via `tools/visuals/align_text.py --words ../audio/words_tight.json`. *(Never use AI image gen for text/numbers.)*
   4. **`screenshot` / `capture_ui`**: Real webpage, study, article, or dashboard → `tools/visuals/capture_ui.py --highlight "<phrase>" --blur-surround` (or `snap.py` / `browser` subagent) saved into global `assets/refs/`.
   5. **`archival` / `stock_burst`**: Real history, athletes, places, or 2–3 fast-pace photo bursts → `tools/visuals/stock_media.py` (Openverse + Wikimedia) or `archival.py`, saved into global `assets/refs/`.
   6. **`movie_clip` / `clip_cut`**: Short 1–8s fair-use movie/talk-show/interview cut → `tools/visuals/clip_cut.py` (`yt-dlp --download-sections` + black-bar crop) into global `assets/clips/`, paired with `clip_overlay` dashed callouts where helpful.
   7. **`motion_card`**: Pure kinetic text/callout scene (`text_punch` / `align_text`).
   8. **`manual`**: Proprietary screen recording or custom footage only the user has.
3. If `GOOGLE_SHEET_ID` is set in `.env`, update Master Google Sheet `Status` → **`Editing`** (if not already `Editing`).

---

## Step 2.5: Visual / Meme Shopping List (`visuals/asset_brief.md` — Mandatory Gate Before Editing)
> **Purpose**: Propose exact meme, Wojak/Pepe, reaction GIF/clip, or image slots upfront so the user can manually curate the best visual jokes before timeline editing begins.

1. **Auto-Match Existing Library First**: Recursively scan global `assets/memes/` and map already-available memes/Wojaks/clips to scenes in `manifest.json`.
2. **Generate `visuals/asset_brief.md`**: List every scene across the video grouped by batch (`start_s → end_s`, spoken line, recommended composition: `meme_card`, `meme_full`, `text_punch`, `book_cover`), flagging:
   - **`[MATCHED]`**: Existing asset filename in `assets/memes/` + whether it fits cleanly or could be upgraded.
   - **`[NEEDED]`**: Missing manual meme/Wojak/Pepe slots, with **2–3 exact search keywords/vibes** (e.g., `"Doomer Wojak staring ceiling 1am"`, `"Patrick Bateman nodding meme"`, `"SpongeBob panicking"`) and global destination path `assets/memes/<descriptive_name>.<ext>`.
3. **Parallel Multi-Agent Browser Sourcing (`Propose -> Parallel Fan-Out -> You Pick`)**:
   - **Never hunt multiple slots sequentially in a single browser tab** — split `[NEEDED]` slots across **parallel `browser` subagents (`Model: "flash"`, 1 subagent per slot)** so each agent finishes in 1–2 minutes.
   - Each slot agent pulls from **zero-login sources first** (keep Pinterest strictly optional):
     1. **Wikimedia Commons / Wikipedia** (`tools/visuals/archival.py`) & **Pexels / Unsplash** for real scene photos, objects, locations, and historical art/portraits.
     2. **Tenor / GIPHY / Imgflip / Know Your Meme** for reaction memes, GIFs/MP4s (return direct `https://media.tenor.com/.../*.mp4` CDN URLs after visual check so parent downloads via `curl`), and Wojaks/Pepes.
     3. **Pinterest** *(optional fallback only)* when a specific mood/Wojak isn't found on open sources (pause if login prompts; never bypass).
   - Stage downloaded candidates into `visuals/_candidates/`, generate/inspect a visual contact sheet (`read_file`), and let the user pick winners or skip slots (auto-filled from `assets/memes/` or `text_punch`).
   - Save approved assets **only into global folders** (`assets/memes/`, `assets/refs/`, `assets/clips/`) — never `channels/<slug>/assets/memes/` — before running Step 3 / Step 4.

---

## Step 3: Initialize FilmCraft Project (Once Per Video)
1. Ensure `FilmCraft.app` is open (`/Applications/FilmCraft.app`) and create/open the `1920x1080`, `30 fps` sequence (`video: 5, audio: 3`).
2. Render the continuous textured brand canvas (`render_shot.py --type canvas --spec '{"color":"#FAF9F0","grain":true}' --out visuals/00_canvas.png`) using `BRAND.md` hex color and place it on **`V1`** spanning `0.0s → estimated end` (extend as needed on final polish).
3. Import `sfx/` and `bgm/` (plus `audio/batches/b01_tight.wav` or legacy `audio/voice_tight.wav` if present) and place optional ducked BGM on **`A3`** at `-18dB`. Under Option A batched audio, each batch's `audio/batches/b0N_tight.wav` is synthesized & placed sequentially on **`A1`** inside Step 4 so downstream timing never ripples earlier edits.

---

## Step 4: Batch Loop (~30–40s per Batch)
Process one `batch` at a time (`Batch 1`, `Batch 2`, ...), skipping batches already marked `done` in `manifest.json` so interrupted sessions resume cleanly:

0. **Ensure Batch `N` Audio Is Ready (`Kokoro-82M` Batched VO)**:
   - Check `audio/batches/index.json`: if Batch `N` (`b0N_tight.wav`) is `pending` (and this video is not using legacy `voice_tight.wav`), synthesize it right now and refresh `manifest.json` timestamps:
     ```bash
     ROOT="$(pwd)"
     cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
     "$ROOT/.venv/bin/python" "$ROOT/tools/audio/synth_batch.py" --batch <N>
     cd ../visuals
     "$ROOT/.venv/bin/python" "$ROOT/tools/visuals/manifest.py" \
       --script ../script.md --batches-index ../audio/batches/index.json --preserve-existing --out manifest.json
     ```
   - `media_import` `audio/batches/b0N_tight.wav` and place it on **`A1`** at `offset_s` from `batches/index.json` (skip if legacy `voice_tight.wav` already spans the full track).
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
