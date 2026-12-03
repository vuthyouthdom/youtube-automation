---
description: Initialize a new YouTube channel folder (ABOUT.md, BRAND.md, assets/) and generate YouTube Studio SEO & trust setup
---

# Channel Setup Workflow (`/setup`)

```
[1. Define Channel Slug & Niche] ──► [2. Scaffold from docs/template/]
                                                 │
                                                 ▼
[4. Cold-Start Trust Checklist] ◄── [3. Generate Studio SEO (Desc + Keywords)]
```

---

## Step 1: Define Channel Slug & Core Identity
1. Ask the user for:
   - **`<channel-slug>`** (lowercase kebab-case, e.g., `channel-2`, `ai-finance-lab`)
   - **Core Niche & 3–5 Seed Keywords** (e.g., via `python3 tools/yt.py suggest "<topic>" --json`)
   - **2–3 Reference Channel/Video URLs** (for `ABOUT.md` competitors + `BRAND.md` visual pacing)

---

## Step 2: Scaffold Channel Directory
Copy templates from `docs/template/` and create the channel folder structure:
```text
channels/<channel-slug>/
├── ABOUT.md     # Copied from docs/template/ABOUT.md & populated
├── BRAND.md     # Copied from docs/template/BRAND.md & populated
├── assets/      # Channel-specific reusable cutouts, icons, refs
└── videos/      # Per-video folders created by /input
```
- Fill out `ABOUT.md` first (Purpose, Direction, Vision, Mission, Format, Narrator POV, Competitors).
- Fill out `BRAND.md` (Resolution, Colors, Fonts, Edge-TTS Voice/Rate/Pitch, Thumbnail System).

---

## Step 3: Generate YouTube Studio SEO (E'Calm Trust & Discovery)
Using the channel's niche and validated keywords, generate and present copy-paste ready metadata:

1. **YouTube Channel Description (`500–900` characters)**:
   - **First Sentence**: Place the single strongest primary keyword naturally within the **first 100 characters**.
   - **Second Sentence**: Name the target audience (`"Whether you're..."`) + 1 secondary keyword.
   - **Body (2–3 sentences)**: Describe video formats using real search-intent phrasing (zero keyword stuffing).
   - **Value / Cadence Line**: What unique edge the channel delivers + upload cadence.
   - **CTA**: Clear, tailored subscribe prompt.
   - **Rules**: Second-person (`you`/`your`), **zero hashtags**, **no clickbait/vague filler**.
2. **5–8 YouTube Studio Channel Keywords**:
   - Paste into `YouTube Studio > Settings > Channel > Basic Info > Keywords`.

---

## Step 4: Cold-Start Algorithmic Trust Checklist
Remind the user to complete these before publishing Video #1 (prevents random-cohort testing & `<1%` CTR traps):
- [ ] **Phone Verification** (`Intermediate Features` — unlocks custom thumbnails)
- [ ] **Advanced Features** enabled (unlocks automated multilingual dubbing & higher upload limits)
- [ ] **Audience Setting**: Explicitly set *"No, set this channel as not made for kids"*
- [ ] **Master Google Sheet (Optional)**: If `GOOGLE_SHEET_ID` is set in `.env`, create tab `<channel-slug>` with the 11-column header (`# | Created | Pillar | Title | Thumbnail Concept | Status | Target Date | Duration | YouTube URL | 7d Views / CTR | Folder`), add Status/Pillar dropdown validation, and add a summary row to the `Channels` Overview tab.
