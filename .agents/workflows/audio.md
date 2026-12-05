---
description: Split script into ~35s scene batches and synthesize Kokoro-82M audio, word timestamps, and 2-pass tightened WAVs batch-by-batch
---

# Phase 3: Batched Audio Workflow (`/audio`)

> **Pipeline Model (Kokoro-82M + Batched VO)**: Instead of generating one monolithic audio file up front, `script.md` is split on `[SCENE]` boundaries into ~35s batches (`audio/batches/b01.txt .. bNN.txt`). By default, **Batch 1** is synthesized and ear-checked first; remaining batches (`b02 .. bNN`) are synthesized on-demand inside `/edit` right alongside each visual batch (or run with `--all` if pre-generating the full track).

```
[1. Select Channel & Video] ──► [2. Load BRAND.md + Split Script (batch_vo.py)]
                                                       │
                                                       ▼
[5. Ear-Check Batch 1 & Update Sheet] ◄── [4. Manifest Sync] ◄── [3. Synth Batch N (kokoro_tts → transcribe → 2-pass tighten)]
```

---

## Step 1: Select Channel & Scripted Video
1. Ask the user which channel folder in `channels/` to target if not already specified.
2. Read the channel's `channels/<channel-slug>/BRAND.md` (Section 5: Sound & Audio — `Kokoro Voice`, `Kokoro Speed`).
3. List videos under `channels/<channel-slug>/videos/` that have `script.md` (or check Master Google Sheet tab `<channel-slug>` using `GOOGLE_SHEET_ID` from `.env` where `Status = Scripted`) and ask which `<video-slug>` to process.

---

## Step 2: Prepare Audio Directory & Split Into Scene-Aligned Batches
1. Create `channels/<channel-slug>/videos/<video-slug>/audio/` if it does not exist.
2. Run `batch_vo.py` to split `../script.md` on `[SCENE]` boundaries (~35s / ~95 spoken words per batch) into `audio/batches/b01.txt .. bNN.txt` and `audio/batches/index.json`:
   ```bash
   ROOT="$(pwd)"
   cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
   "$ROOT/.venv/bin/python" "$ROOT/tools/audio/batch_vo.py" \
     --script ../script.md \
     --out-dir batches \
     --target-seconds 35
   ```
   *(If `../visuals/manifest.json` already exists, pass `--manifest ../visuals/manifest.json` to keep existing batch boundaries exact.)*

---

## Step 3: Synthesize, Transcribe & 2-Pass Tighten Batch `N` (`Kokoro-82M` Only)
Run `synth_batch.py` (uses `kokoro_tts.py` + `transcribe.py` + 2-pass `-14 LUFS` `tighten.py`, reading voice & speed from `BRAND.md` Section 5 unless overridden):

- **Default (Recommended — Batch 1 first for ear-check, then `b02..bNN` inside `/edit`)**:
  ```bash
  ROOT="$(pwd)"
  cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
  "$ROOT/.venv/bin/python" "$ROOT/tools/audio/synth_batch.py" --batch 1
  ```
- **Optional (Pre-generate all batches at once)**:
  Pass `--all` (and optionally `--concat` if a single fallback `voice_tight.wav` is also needed).
- **Re-synthesize one batch after script or speed tweak**:
  Edit `batches/b0N.txt` (or `../script.md` and re-run `batch_vo.py`) and run:
  ```bash
  "$ROOT/.venv/bin/python" "$ROOT/tools/audio/synth_batch.py" --batch <N> --force
  ```

Outputs inside `channels/<channel-slug>/videos/<video-slug>/audio/`:
- `batches/b0N.wav` (raw Kokoro synthesis)
- `batches/b0N_words.json` (raw Whisper word timestamps)
- `batches/b0N_tight.wav` (silence-trimmed `>0.30s → 0.22s`, 2-pass linear `-14 LUFS` 48kHz WAV)
- `batches/b0N_words_tight.json` (batch-local word timestamps)
- `batches/b0N_cuts.json` (silence cut map)
- `batches/index.json` (exact `duration_s` & sequence `offset_s` per batch)
- `words_tight.json` (combined sequence-offset word timestamps across all synthesized batches)

---

## Step 4: Sync `visuals/manifest.json` Timestamps
Run `manifest.py` so `Batch 1` (and any other synthesized batches) receive exact `start_s`/`end_s` timestamps while future batches retain their planned grouping:
```bash
ROOT="$(pwd)"
cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/visuals"
"$ROOT/.venv/bin/python" "$ROOT/tools/visuals/manifest.py" \
  --script ../script.md \
  --batches-index ../audio/batches/index.json \
  --preserve-existing \
  --out manifest.json
```

---

## Step 5: Human Ear-Check Gate & Sheet Update
1. Report Batch 1 word count, tightened duration, Kokoro voice/speed, and any `transcribe.py` gap warnings.
2. Ask the user to ear-check `audio/batches/b01_tight.wav` for hook delivery, pacing, and pronunciation:
   - If the user adjusts phrasing, pronunciation, voice, or speed: update `batches/b01.txt` / `script.md` / `BRAND.md` Section 5, append a dated rule under `BRAND.md` Section 7/8 (**Self-Learning Rules**), and re-run `synth_batch.py --batch 1 --force`.
3. Once approved, if `GOOGLE_SHEET_ID` is set in `.env`, update the matching row's `Status` (Column `F`) from `Scripted` to **`Audio Ready`** (and fill `Duration` Column `H` once all batches are synthesized). Continue directly into `/edit`.
