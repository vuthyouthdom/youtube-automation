# <Channel Name> — BRAND (Visual & Editing Guide)

## 1. Format & Resolution
- **Aspect & Canvas**: `16:9` (`3840x2160` 4K 60fps export for VP09/AV1 codec forcing)
- **Visual Archetype**: <!-- Hand-drawn stick-man scenes | Dark-paper cutouts | Illustrated scenes | Motion cards -->
- **Scene Grammar**: Uses the **8 Full-Stage Scene Types** (`stick_scene`, `dialogue_scene`, `diagram_scene`, `inset_reaction`, `meme_cutaway`, `text_punch`, `chapter_card`, `red_x_slam` — see `docs/scene-architecture.md`). Never glue a character to one side in a rigid 2-column split across the whole video.
- **Layout & Framing**: Scene-driven full-stage framing (`x = 960` center for `meme_cutaway`, `text_punch`, `chapter_card`, and `stick_scene`; organic balance for `dialogue_scene`, `diagram_scene`, and `inset_reaction`).

## 2. Colors
- **Background**: `#...` <!-- compound base layer so zero black gaps appear -->
- **Primary Text**: `#...`
- **Accent / Highlight**: `#...` <!-- 1–2 max; never flood full sentences in accent -->
- **Card / Overlay**: `#...`

## 3. Typography & Captions
- **Heading Font**: <!-- Font, weight, size, alignment -->
- **Body / Caption Font**: <!-- Font, weight, stroke/shadow, max words per line -->
- **Caption Rule**: <!-- Synced word-by-word | key-phrase cards | bottom-third safe zone -->

## 4. Motion, Pacing & Camera
- **Cut / Pattern-Interrupt Cadence**: Small, unified full-stage scene every `1.5–4s` with additive layer entrances (`0.0s → +0.35s → +0.8s`).
- **Character Liveness**: Steady per-beat scene PNGs with gentle FilmCraft `motion` scale/position drift (`100 → 104`); never cycle `0.25–0.35s` boil/blink frame loops or swap facial expressions every second.
- **Camera / Easing**: `easeOut` pop-ins (`92 → 102` over `0.15s`), `gaussian_blur` (`22 → 0`), and `60–65%` centered `meme_cutaway` push-ins with `drop_shadow`.
- **Visual Cues**: Build custom scene SVGs (`tools/visuals/render_scene.py`) with props/environments instead of relying only on sample expression poses; slam `#EF4444` Red `X` directly over rejected objects.

## 5. Sound & Audio
- **Kokoro Voice**: `am_liam` <!-- e.g., am_liam, am_michael, am_adam, af_heart, af_bella -->
- **Kokoro Speed**: `1.08` <!-- e.g., 1.00–1.15 -->
- **Voiceover Processing**: Synthesize batch-by-batch (~35s scene-aligned chunks) with `kokoro_tts.py`, trim silences (`>0.30s` → `0.22s`), and 2-pass linear normalize to `-14 LUFS` via `synth_batch.py` / `tighten.py`
- **BGM**: <!-- Genre/mood, ducked to -15dB to -20dB under VO (Phase 4) -->
- **SFX**: <!-- Subtle transition/whoosh/pop only on key beats (Phase 4) -->

## 6. Thumbnail System
- **Repeatable Template**: <!-- Max 3 elements, 2–4 words, high-contrast focal point -->
- **Title Congruence**: Thumbnail never repeats the exact title words

## 7. Reference Channels / Videos
- <!-- 2–3 reference URLs whose visual pacing/look this channel models -->

## 8. Self-Learning Rules (Dated)
- **[YYYY-MM-DD]**: <!-- Auto-appended by agent whenever you correct an edit/frame -->
