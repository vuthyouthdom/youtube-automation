---
name: editing-sound
description: Sound effects (SFX) placement and background music (BGM) ducking rules for faceless YouTube edits. Use during /edit when populating A2 (SFX) and A3 (BGM).
---

# Editing Sound (`editing-sound`)

## 1. SFX Trigger Mapping (`A2`)
Place crisp, short SFX (`channels/<slug>/assets/sfx/` priority, `assets/sfx/` fallback) on `A2` aligned to the exact `start_s` of the visual cut:

| Visual Beat Type | SFX File | Gain / Note |
| :--- | :--- | :--- |
| **`ui_*` / `book_cover` / Checklist** | `pop.wav` | Crisp UI pop (`0dB` to `-4dB`) on card entrance. |
| **Transition / `meme_gif` / Scene Shift** | `whoosh.wav` | Soft whoosh (`-6dB`) when shifting to a new metaphor or meme. |
| **Blunt Truth / Red X / Failure / Hook Punch** | `thud.wav` | Impact thud (`-3dB` to `-6dB`) on hard contrarian lines or red strikeouts. |

- **Spacing Rule**: Never place SFX on *every* 1.5s cut — hit **~40–60%** of cuts (key punches, UI entrances, and metaphor shifts) so the mix stays punchy, not noisy.

## 2. BGM Rules (`A3`)
- **Level**: `-18dB` to `-22dB` under `-14 LUFS` voiceover.
- **Truth-Punch Silence**: Cut/fade BGM completely (`-inf` or gap) on blunt truth punches or rhetorical questions, then bring it back on the next beat.
