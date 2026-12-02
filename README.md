# YouTube Automation

A semi-automated faceless YouTube production workspace built around **human-in-the-loop taste** and **AI-assisted research, scripting, audio alignment, and timeline assembly**.

Python scripts and MCP tools handle outlier research, SQLite caching, voiceover tightening, word-level timing, and rough timeline assembly—while you own the channel POV, creative angles, and final editorial approval.

---

## How the Pipeline Works

```
  /setup  ──►  /input  ──►  /script  ──►  /audio  ──►  /edit
 Channel      Research     Retention     TTS +        Batched
  Init        & Grill       Script      Tighten      Timeline
```

| Phase | Trigger | What Happens | Outputs |
| :--- | :--- | :--- | :--- |
| **0. Setup** | `/setup` | Scaffold a channel from `docs/template/`, define niche/voice/visuals, generate YouTube Studio SEO & trust checklist | `channels/<slug>/ABOUT.md`, `BRAND.md`, `assets/`, `videos/` |
| **1. Ideate** | `/input` | 5-stage YouTube research (`tools/yt.py` + `tools/yt.db`), comment-gap mining, 3–5 ranked angles, 3-Question Grill | `channels/<slug>/videos/<video>/research.md` (+ optional Google Sheet row) |
| **2. Script** | `/script` | Retention script using `ABOUT.md` + `research.md`, `[SCENE]` visual cues every ~10–15 words, anti-slop quality gates | `script.md`, `vo.txt` |
| **3. Audio** | `/audio` | Synthesize VO via `edge-tts` (from `BRAND.md`), transcribe word timestamps (`faster-whisper`), trim dead air & normalize to `-14 LUFS` | `audio/voice.mp3`, `voice_tight.wav`, `words_tight.json`, `cuts.json` |
| **4. Edit** | `/edit` | Build `visuals/manifest.json` in ~30–40s batches, render/collect assets, assemble 5-layer timeline in FilmCraft with live review & self-learning rules | `visuals/*`, `edit/*.fcproj`, dated rules in `BRAND.md` |

---

## Prerequisites

- **Python 3.11+**
- **`ffmpeg` & `ffprobe`** (required for `tools/audio/transcribe.py`, `tools/audio/tighten.py`, and `yt.py watch`)
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt install ffmpeg`
- **Optional — AI Coding Agent with Workflows/Skills**: Built for agent workspaces (e.g., Antigravity) that read [`AGENTS.md`](AGENTS.md), [`.agents/workflows/`](.agents/workflows/), and [`.agents/skills/`](.agents/skills/). You can also run all CLI scripts in `tools/` standalone.
- **Optional — Google Sheets MCP (`gsheets`)**: Used to track ideas and production status across channels in a single Master Sheet (one tab per channel). If omitted, all state lives locally in `channels/<channel-slug>/videos/`.
- **Optional — FilmCraft (`filmcraft` MCP)**: Used in Phase 4 (`/edit`) for live 5-layer timeline assembly and scrubbing.

---

## Quickstart

### 1. Clone & Set Up Python Environment

```bash
git clone <your-repo-url>
cd youtube-automation

python3 -m venv .venv
source .venv/bin/activate
pip install -r tools/requirements.txt

# Required for HTML/CSS shot rendering (render_shot.py) and webpage capture (snap.py)
playwright install chromium
```

### 2. Configure Optional Google Sheet Tracking

```bash
cp .env.example .env
```

If you want to sync video ideas and status to Google Sheets:
1. Create a Google Sheet and copy its ID from the URL (`https://docs.google.com/spreadsheets/d/<GOOGLE_SHEET_ID>/edit`).
2. Paste it into `.env` as `GOOGLE_SHEET_ID=<your-id>`.
3. Leave `GOOGLE_SHEET_ID=` blank if you prefer local-only tracking inside `channels/`.

### 3. Add Your Own Shared Media Assets (Optional)

Drop any royalty-free background music or sound effects you want available across all channels into:
- `assets/bgm/` — background music tracks
- `assets/sfx/` — sound effects (e.g., `pop.wav`, `whoosh.wav`, `thud.wav`)

Channel-specific assets placed inside `channels/<channel-slug>/assets/` take priority over global `assets/`.

---

## Creating & Running Your Own Channels

All personal channels live inside `channels/` and are **gitignored by default** so your niche research, scripts, voiceovers, and project files stay private on your machine.

### Option A: Using Agent Workflows (`/setup` → `/edit`)

1. Run **`/setup`** in your agent chat to create `channels/<your-channel-slug>/` from [`docs/template/ABOUT.md`](docs/template/ABOUT.md) and [`docs/template/BRAND.md`](docs/template/BRAND.md).
2. Run **`/input <topic, @competitor, or video URL>`** to research outliers, mine comment gaps, answer the 3-Question Grill, and save `research.md`.
3. Run **`/script`** to draft `script.md` and `vo.txt`.
4. Run **`/audio`** to generate `voice_tight.wav` and `words_tight.json`.
5. Run **`/edit`** to build `manifest.json`, generate/collect visuals in 30–40s batches, and assemble the timeline.

> **Important Scope Rule**: `/input` and `/script` read **`ABOUT.md` only** (niche, voice, POV, competitors). `BRAND.md` is strictly for **visuals and audio** (Phase 3+). Whenever you correct an edit during `/audio` or `/edit`, log a dated rule under `## Self-Learning Rules (Dated)` in `BRAND.md` so future batches avoid the same mistake.

### Option B: Manual Channel Setup + Standalone CLI Tools

If you aren't using slash-command workflows, copy the templates manually:

```bash
mkdir -p channels/my-channel/{assets/bgm,assets/sfx,videos}
cp docs/template/ABOUT.md channels/my-channel/ABOUT.md
cp docs/template/BRAND.md channels/my-channel/BRAND.md
```

Then run the CLI tools directly:

```bash
# Phase 1: Zero-API-key YouTube research (cached in tools/yt.db)
.venv/bin/python tools/yt.py outliers "@handle" --limit 15 --json
.venv/bin/python tools/yt.py search "your topic" --limit 8 --json
.venv/bin/python tools/yt.py suggest "your topic" --json
.venv/bin/python tools/yt.py transcript "https://www.youtube.com/watch?v=..." --json
.venv/bin/python tools/yt.py comments "https://www.youtube.com/watch?v=..." --limit 30 --json
.venv/bin/python tools/yt.py watch "https://www.youtube.com/watch?v=..."   # <=480p frames + 4x3 contact sheets
.venv/bin/python tools/yt.py db                                            # inspect SQLite cache

# Phase 3: TTS + word timestamps + silence tightening (-14 LUFS)
cd channels/my-channel/videos/my-video/audio
../../../../.venv/bin/edge-tts --voice "en-US-AndrewNeural" --file ../vo.txt --write-media voice.mp3
../../../../.venv/bin/python ../../../../tools/audio/transcribe.py voice.mp3 ../vo.txt
../../../../.venv/bin/python ../../../../tools/audio/tighten.py

# Phase 4: Visual manifest, HTML/CSS transparent shot rendering, webpage capture & verification
cd ../visuals
../../../../.venv/bin/python ../../../../tools/visuals/manifest.py --script ../script.md --words ../audio/words_tight.json --out manifest.json --batch-seconds 35
../../../../.venv/bin/python ../../../../tools/visuals/render_shot.py --type canvas --spec '{"color":"#FAF9F0","grain":true}' --out 00_canvas.png
../../../../.venv/bin/python ../../../../tools/visuals/snap.py --url "https://example.com" --out ref.png
../../../../.venv/bin/python ../../../../tools/visuals/archival.py --query "keyword"
../../../../.venv/bin/python ../../../../tools/visuals/check_visuals.py --manifest manifest.json
```

---

## Repository Structure

```text
youtube-automation/
├── AGENTS.md                  # Agent operating manual & core production rules
├── README.md                  # Setup & usage guide
├── LICENSE                    # MIT License
├── .env.example               # Optional configuration template (GOOGLE_SHEET_ID)
├── .gitignore                 # Keeps channels/, .env, .venv/, yt.db, and watch/ local
├── .agents/
│   ├── workflows/             # /setup, /input, /script, /audio, /edit definitions
│   └── skills/                # Editing skills (shots, motion, effects, sound)
├── docs/
│   └── template/              # Starter ABOUT.md and BRAND.md templates for new channels
├── assets/                    # Global shared BGM & SFX (gitignored media; add your own)
│   ├── bgm/
│   └── sfx/
├── channels/                  # Your private channels & videos (gitignored)
└── tools/
    ├── requirements.txt       # Python dependencies for all phases
    ├── yt.py                  # Unified YouTube research CLI (+ local yt.db cache)
    ├── audio/                 # transcribe.py & tighten.py
    └── visuals/               # manifest.py, render_shot.py, snap.py, archival.py, check_visuals.py
```

---

## What Stays Local (Gitignored)

The [`.gitignore`](.gitignore) excludes all personal, secret, and heavy generated artifacts so you can safely fork or commit updates to your workflow without leaking channel data:

- `channels/*` — all channel configs, scripts, voiceovers, visuals, and project files
- `.env` — your personal Google Sheet ID or environment overrides
- `.venv/` — local Python virtual environment
- `tools/yt.db` & `tools/watch/` — local SQLite research cache and downloaded reference frames/videos
- `assets/bgm/*` & `assets/sfx/*` — your own royalty-free music and sound effects

---

## License

[MIT](LICENSE)
