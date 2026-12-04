---
name: editing-effects
description: FilmCraft built-in visual effects, Cubic Ease keyframe curves, and multi-step compositing patterns (1-frame blur-to-crisp pop, Vibration-Flash & Directional-Blur bridges, rounded_crop + feathered drop shadow, Gaussian blur backdrop, spotlight vignette, additive text, Red X slam). Use during /edit alongside editing-motion.
---

# Editing Effects & Compositing (`editing-effects`)

## 1. Verified FilmCraft Built-In Effect IDs (`effects.apply`)
Apply directly to `V2`–`V5` clips via `command_run("effects.apply", {"clips": [id], "effect": "<id>"})`:

| Effect ID | Key Params | Use Case |
| :--- | :--- | :--- |
| **`drop_shadow`** | `opacity` (`50`), `direction` (`135`), `distance` (`6`), `softness` (`18–24`) | Apply to **all** raw `meme_gif` and `webpage_snap` clips on `V3` so they float cleanly above `V1`. |
| **`rounded_crop`** | `radius` (`28–40`), `feather` (`0`), `border` (`0`) | Curve corners of `meme_cutaway` & `inset_reaction` overlays on `V3` before `drop_shadow` (`BEOGncyhwNo` pattern). |
| **`gaussian_blur`** | `blurriness` | 1) **1-Frame Blur-to-Crisp Pop (`0.15s`)**: keyframe `blurriness: 22 → 0` over `0.15s` paired with `motion.scale` zoom-in.<br>2) **Blurred B-Roll Backdrop**: static `blurriness: 25–40` on full-screen `V2` photo/video behind sharp `V3`/`V4` UI & text. |
| **`directional_blur`** | `direction` (`0` vertical / `90` horizontal), `length` (`35 → 0`) | **Directional-Blur Entrance / Bridge (`0.15s`)**: keyframe `length: 35 → 0` over `0.15s` on scene swaps, slide-ins, or `chapter_card` resets. |
| **`brightness_contrast`** | `brightness`, `contrast` | **Vibration-Flash Bridge (`0.12s`)**: keyframe `brightness: 65 → 0` across first `3–4` frames of a major topic cut (often paired with `directional_blur` + `camera_shake` + `whoosh.wav`). |
| **`camera_shake`** | `amount` (`15–25`), `frequency` (`14`), `motion_blur` (`0.5`) | Micro-vibration during `0.12s` Vibration-Flash bridges or blunt truth impact hits. |
| **`lumetri`** | `vignette_on`, `vignette_amount`, `vignette_midpoint`, `vignette_feather` | **Spotlight / Edge Vignette**: subtle `-0.8` edge falloff on light scenes so centered overlays pop, or `-2.0` for dark/night introspection beats. |

---

## 2. Keyframe Easing Rule (`Cubic Ease` — Never Linear)
Linear keyframes feel robotic (`BEOGncyhwNo`). After creating keyframes with `effects.setParam(..., keyframe: true, time: ...)`, apply **Cubic Ease-Out** on entrance/exit keyframes:
- `effects.setInterpolation({"clip": id, "effect": "motion", "param": "scale", "mediaTime": 0, "interpolation": "easeOut"})` (or `"bezier"`).
- Optionally refine curve tension via `effects.setKeyframe({"clip": id, "effect": "motion", "param": "scale", "mediaTime": 0, "outInfluence": 0.75, "inInfluence": 0.25})`.

---

## 3. Bridge & Multi-Layer Compositing Patterns (See `library/scenes/_bridges.json`)
- **Vibration-Flash Bridge (`0.12s`)** (`BEOGncyhwNo` / major chapter or metaphor cut):
  - First `3–4` frames of incoming `V2`/`V3` clip: `brightness_contrast` (`brightness: 65 → 0`), `directional_blur` (`length: 30 → 0`), `camera_shake` (`amount: 18 → 0` or trimmed `0.12s` hit) + `whoosh.wav` on `A2`.
- **Directional-Blur Slide/Pop (`0.15s`)** (`meme_cutaway` / `chapter_card` / `diagram_scene`):
  - `0.00s → 0.15s`: `directional_blur.length: 35 → 0` + `motion.scale: 92 → 100` (`easeOut`).
- **Rounded Meme Card (`V3`)** (`BEOGncyhwNo` overlay framing):
  - `rounded_crop` (`radius: 32`) + `drop_shadow` (`softness: 20, distance: 8, opacity: 45`) + gentle `motion.scale` push-in (`base → base + 6`, `easeOut`).
- **Word-by-Word Additive Text (`0.16–0.4s` steps)** (`text_punch/additive_word_build`):
  - Render word-accumulation frames and place each frame on `V4` at the exact `start` of its spoken word in `words_tight.json`.
- **Red `X` Markup Slam (`V5`)** (`red_x_slam/slam_over_scene`):
  - Overlay `red_x` PNG on `V5` `+0.35–0.6s` after `V2`/`V3` subject enters, paired with `thud.wav` on `A2` and `84% → 104%` (`easeOut`) scale pop-in.
