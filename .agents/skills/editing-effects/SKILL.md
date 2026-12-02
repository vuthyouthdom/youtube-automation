---
name: editing-effects
description: FilmCraft built-in visual effects and multi-step compositing patterns (1-frame blur-to-crisp pop, drop shadow, Gaussian blur backdrop, white flash reset, spotlight vignette, incremental/additive text, sequential checklists). Use during /edit alongside editing-motion.
---

# Editing Effects & Compositing (`editing-effects`)

## 1. Verified FilmCraft Built-In Effect IDs (`effects.apply`)
Apply directly to `V2`–`V5` clips via `command_run("effects.apply", {"clips": [id], "effect": "<id>"})`:

| Effect ID | Key Params | Use Case |
| :--- | :--- | :--- |
| **`drop_shadow`** | opacity, distance, softness | Apply to **all** raw `meme_gif` and `webpage_snap` clips on `V3` so they float cleanly above `V1`. |
| **`gaussian_blur`** | `blurriness` | 1) **1-Frame Blur-to-Crisp Pop (`0.15s`)**: keyframe `blurriness: 22 → 0` over `0.15s` paired with `motion.scale` zoom-in (`Fdc1E0VjbZc` entrance).<br>2) **Blurred B-Roll Backdrop**: static `blurriness: 25–40` on full-screen `V2` photo/video behind sharp `V3`/`V4` UI & text. |
| **`directional_blur`** | direction, length | Keyframe `length: 25 → 0` over `0.15s` on horizontal `slide_in` entrances. |
| **`lumetri`** | `vignette_on`, `vignette_amount`, `vignette_midpoint`, `vignette_feather` | **Spotlight / Vignette Focus**: darken edges during "stuck / night / introspection" beats. |
| **`tint`** / **`brightness_contrast`** | brightness, contrast | Dim/tint scenes for night/fatigue beats or **White Flash Reset (`0.16s`)** out of dark UI takeovers (`brightness: 100 → 0`). |

## 2. Progressive & Multi-Layer Compositing Patterns
- **Word-by-Word Additive Text (`0.16–0.4s` steps)** (`Fdc1E0VjbZc`):
  - Render word-accumulation frames via `render_shot.py --type additive_text` and place each frame on `V4` at the exact `start` of its spoken word in `words_tight.json` (no transition gap).
- **Blurred Backdrop + Crisp Foreground** (`hCSHuvDejGA`):
  - `V2`: Full-screen photo/B-roll with `gaussian_blur` (`blurriness: 30`)
  - `V3`: Sharp right-aligned `ui_*` card (`x: 1320`)
  - `V4`: Sharp left-aligned `text_punch` (`x: 540`)
- **Sequential Checklist + Stat Escalation** (`hCSHuvDejGA`, `Qg1nFGl-YZc`):
  - Place `notion_checklist` with `visible_count: 1 → 2 → 3` (or `stat_counter` `10 → 100 → 200`) on `V3` synced to `pop.wav` on `A2`.
- **Red `X` Markup Slam (`V5`)** (`MGXwxwYMgfU`):
  - Overlay `red_x` PNG on `V5` `+0.4–0.7s` after `V3` subject enters, paired with `thud.wav` on `A2` and `88% → 100%` scale pop-in.
