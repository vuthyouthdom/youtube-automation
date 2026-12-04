---
description: Generate TTS voiceover, word-level timestamps, and tightened normalized audio for a scripted video
---

# Phase 3: Audio Workflow (`/audio`)

```
[1. Select Channel & Video] ──► [2. Load BRAND.md + vo.txt]
                                           │
                                           ▼
[5. Ear-Check & Update Sheet] ◄── [4. Transcribe & Tighten] ◄── [3. Synthesize VO (edge-tts)]
```

---

## Step 1: Select Channel & Scripted Video
1. Ask the user which channel folder in `channels/` to target (e.g., `channel-1`) if not already specified.
2. Read the channel's `channels/<channel-slug>/BRAND.md` (Section 5: Sound & Audio — `Edge-TTS Voice`, `Edge-TTS Rate / Pitch`).
3. List videos under `channels/<channel-slug>/videos/` that have `vo.txt` (or check Master Google Sheet tab `<channel-slug>` using `GOOGLE_SHEET_ID` from `.env` where `Status = Scripted`) and ask which `<video-slug>` to process.

---

## Step 2: Prepare Audio Directory
1. Create `channels/<channel-slug>/videos/<video-slug>/audio/` if it does not exist.
2. Verify `channels/<channel-slug>/videos/<video-slug>/vo.txt` exists and contains clean spoken-only text (no `[SCENE]` tags or markdown headers).

---

## Step 3: Synthesize Voiceover (`kokoro` or `edge-tts`)
Check the channel's `BRAND.md` Section 5 for the configured TTS engine and voice settings:

- **If `Kokoro-82M`** (e.g. `am_liam`, `speed: 1.08`):
```bash
ROOT="$(pwd)"
cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
"$ROOT/.venv/bin/python" "$ROOT/tools/audio/kokoro_tts.py" \
  --voice "<Kokoro Voice>" \
  --speed "<Speed>" \
  --file ../vo.txt \
  --out voice.mp3
```

- **If `Edge-TTS`**:
```bash
ROOT="$(pwd)"
cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
"$ROOT/.venv/bin/edge-tts" \
  --voice "<Edge-TTS Voice>" \
  --rate="<Rate>" \
  --pitch="<Pitch>" \
  --file ../vo.txt \
  --write-media voice.mp3
```

---

## Step 4: Word-Level Timestamps & Audio Tightening
1. **Transcribe (`transcribe.py`)**: Run local `faster-whisper` (`small.en`, `int8` CPU) with `../vo.txt` as spelling prompt to generate `words.json`:
```bash
ROOT="$(pwd)"
cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
"$ROOT/.venv/bin/python" \
  "$ROOT/tools/audio/transcribe.py" voice.mp3 ../vo.txt
```
2. **Tighten & Normalize (`tighten.py`)**: Trim pauses `>0.30s` down to `0.22s`, normalize loudness to `-14 LUFS`, and remap word timestamps:
```bash
ROOT="$(pwd)"
cd "$ROOT/channels/<channel-slug>/videos/<video-slug>/audio"
"$ROOT/.venv/bin/python" \
  "$ROOT/tools/audio/tighten.py"
```
3. **Verify Outputs** inside `channels/<channel-slug>/videos/<video-slug>/audio/`:
   - `voice.mp3` (raw Edge-TTS)
   - `words.json` (raw word timestamps)
   - `voice_tight.wav` (tightened, `-14 LUFS` normalized 48kHz WAV)
   - `words_tight.json` (remapped word-by-word timestamps for Phase 4 cuts)
   - `cuts.json` (silence cut map)

---

## Step 5: Human Ear-Check Gate & Sheet Update
1. Report the original vs. tightened duration, word count, and any `transcribe.py` gap warnings.
2. Ask the user to ear-check the first ~20 seconds of `voice_tight.wav` for hook delivery, pacing, and pronunciation:
   - If the user corrects pronunciation, pacing, rate, or pitch: update `vo.txt` / `BRAND.md` Section 5, append a dated rule under `BRAND.md` Section 8 (**Self-Learning Rules**), and re-run Steps 3–4.
3. Once approved, if `GOOGLE_SHEET_ID` is set in `.env`, update the matching row's `Status` (Column `F`) from `Scripted` to **`Audio Ready`** and write the tightened audio **`Duration`** (Column `H`, e.g. `4:30`) in Master Google Sheet (tab `<channel-slug>`).
