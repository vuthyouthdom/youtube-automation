# YouTube Automation — Agent Operating Manual (`AGENTS.md`)

> Semi-automated faceless YouTube production workspace. Scripts and MCP tools handle research, caching, timing, and rough assembly; the human owns creative taste, POV, and final approval.

---

## Architecture

```
youtube-automation/
├── AGENTS.md                  # This operating manual
├── .agents/
│   └── workflows/
│       ├── setup.md           # Channel Init: /setup (ABOUT.md + BRAND.md + YouTube Studio SEO + trust checklist)
│       ├── input.md           # Phase 1: /input (Research → Angles → Grill → research.md + Sheets)
│       ├── script.md          # Phase 2: /script (research.md + ABOUT.md → script.md + vo.txt)
│       ├── audio.md           # Phase 3: /audio (script.md + BRAND.md → batch_vo → kokoro_tts + transcribe + tighten)
│       └── edit.md            # Phase 4: /edit (Batched 30–40s visuals + live FilmCraft timeline assembly)
├── docs/
│   ├── editing-foundation.md  # Master 4-pillar glossary + 10-type × 68-style editing matrix
│   ├── scene-architecture.md  # Quick-reference 10-type × 68-style architecture & positions (from tools/watch/)
│   └── template/
│       ├── ABOUT.md           # Reusable channel ABOUT template
│       └── BRAND.md           # Reusable channel BRAND template (editing & visual guide)
├── library/                   # Global Scene & Style Component Library (10 types × 68 styles + 26 SVG props)
│   ├── catalog.json           # Machine-readable registry of all scene types, styles, and props
│   ├── _catalog_sheet.png     # Visual contact sheet of all style previews
│   ├── themes/                # Palette tokens (stick_cream.json, stick_blue.json, dark_cutout.json)
│   ├── props/                 # Theme-tokenized SVG props (rooms/, fitness_life/, mind_devices/, markup/)
│   └── scenes/                # 01_stick_scene..10_editorial_reference/<style>/ (preset.json, template.svg, preview.png)
├── channels/
│   └── <channel-slug>/        # e.g., channel-1/
│       ├── ABOUT.md           # Purpose, direction, vision, mission, format, voice, POV, competitors (/input + /script)
│       ├── BRAND.md           # Strictly editing & visual guide only (Phase 3+)
│       ├── assets/            # Channel-specific media assets (bgm/, sfx/) — takes priority over global assets/
│       └── videos/
│           └── <video-slug>/
│               ├── research.md # Full /input research, yt.py proof, comments, ref beats, Grill
│               ├── script.md   # Full script with [SCENE] visual cues
│               ├── vo.txt      # Clean spoken-only text for TTS/reading
│               ├── audio/      # Phase 3 batched audio (batches/b0N.txt, b0N_tight.wav, b0N_words_tight.json, index.json, words_tight.json)
│               ├── visuals/    # Phase 4 batched visual assets + manifest.json
│               └── edit/       # Phase 4 FilmCraft project
├── assets/                    # Global shared media assets (memes/, refs/, clips/, bgm/, sfx/) fallback
└── tools/
    ├── yt.py                  # Unified YouTube CLI (outliers, search, suggest, transcript, comments, watch)
    ├── yt.db                  # Local SQLite cache (videos, transcripts, comments)
    ├── watch/                 # Auto-created by yt.py watch (<=480p frames, 4x3 contact sheets, transcripts)
    ├── audio/                 # Phase 3 audio scripts (batch_vo.py, synth_batch.py, kokoro_tts.py, transcribe.py, tighten.py)
    ├── visuals/               # Phase 4 visual helpers (manifest.py, library_tool.py, render_scene.py, render_shot.py, snap.py, archival.py, check_visuals.py)
    └── requirements.txt       # requests, youtube-transcript-api, yt-dlp
```

---

## Core Rules

1. **Tooling Stack**: Use `python3 tools/yt.py` (backed by `tools/yt.db`) for YouTube research, `gsheets` skill for idea tracking, and `filmcraft` MCP (live bridge mode) for batched editing.
2. **Explicit Channel Selection & Scope Separation**: Always ask which `channels/<channel-slug>/` folder to target at the start of `/input` and `/script`. Both `/input` and `/script` read **`ABOUT.md` only** (purpose, direction, vision, mission, format, voice, POV, competitors). `BRAND.md` is strictly for **editing and visual guide only** (used in Phase 3+, never during ideation or scripting).
3. **Master Google Sheet (Tab Per Channel — Optional)**:
   - Read `GOOGLE_SHEET_ID` from `.env` (see `.env.example`). If `GOOGLE_SHEET_ID` is unset or `gsheets` is not configured, skip Sheet sync and track video folders locally in `channels/<channel-slug>/videos/`.
   - Each channel writes to its own tab matching its folder name (e.g., `at-your-edge`), plus a top-level `Channels` Overview tab summarizing counts across channels.
   - **Standard Channel Columns (`A:K`)**: `# | Created | Pillar | Title | Thumbnail Concept | Status | Target Date | Duration | YouTube URL | 7d Views / CTR | Folder`
   - **Valid `Status` Values (Column `F`)**: `Approved → Scripted → Audio Ready → Editing → Edited → Scheduled → Published → Dropped` (long `/input` research & Grill notes stay in `research.md`, not in the Sheet).
4. **No Un-Grilled AI Slop**: Never save generic, un-opinionated ideas to Google Sheets. Every approved idea must pass the **Grill** (POV, Stakes, Human Story/Metaphor) and the **Review Card** confirmation, persisting `research.md` locally before `/script`.
5. **Direct, Compact Responses**: Keep chat replies concise and visual (ASCII flowcharts/cards). Avoid raw markdown pipe tables in chat.
6. **Self-Learning Dated Rules (`BRAND.md`)**: Whenever the user gives a visual, audio, caption, or editing correction (e.g., *"at 0:23 text was off-center"*), immediately append a dated rule (`- **[YYYY-MM-DD]**: ...`) under `## Self-Learning Rules (Dated)` in `channels/<channel-slug>/BRAND.md` so the mistake is never repeated.

---

## Workflow Dispatch

| Workflow | Trigger | Purpose | File |
| :--- | :--- | :--- | :--- |
| **Setup** | `/setup` | Scaffold `channels/<slug>/` + YouTube Studio SEO & trust checklist | [`.agents/workflows/setup.md`](.agents/workflows/setup.md) |
| **Ideate** | `/input` | `/input` $\to$ 5-stage research $\to$ angles $\to$ grill $\to$ `research.md` + Sheets | [`.agents/workflows/input.md`](.agents/workflows/input.md) |
| **Script** | `/script` | `research.md` + `ABOUT.md` $\to$ retention script $\to$ `script.md` + `vo.txt` | [`.agents/workflows/script.md`](.agents/workflows/script.md) |
| **Audio** | `/audio` | `script.md` + `BRAND.md` $\to$ `batch_vo.py` + `kokoro_tts.py` + `transcribe.py` + `tighten.py` | [`.agents/workflows/audio.md`](.agents/workflows/audio.md) |
| **Edit** | `/edit` | Batched 30–40s visuals + live `filmcraft` timeline assembly + review loop | [`.agents/workflows/edit.md`](.agents/workflows/edit.md) |
