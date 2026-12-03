# Workflow: `/input` — Semi-Automated YouTube Ideation

Converts raw inputs (videos, channels, keywords, or raw thoughts) into **validated, gap-backed, personalized video ideas** saved to the Master Google Sheet.

```
[1. Select Channel (ABOUT.md)] ──► [2. Parse /input] ──► [3. 5-Stage Auto-Research]
              │                                                     │
              ▼                                                     ▼
   [6. Save to Sheets] ◄── [5. Review Card] ◄── [4. Angles + 3-Question Grill]
```

---

## Step 1: Channel Selection & Context Load
1. List all folders inside `channels/` (e.g., `channel-1`, `channel-2`).
2. **Always ask** the user via `ask_question` which channel folder to use for this `/input` session.
3. Read **`channels/<channel-name>/ABOUT.md` only** (channel purpose, direction, vision, mission, and narrator POV). Do **not** load `BRAND.md` during `/input` (`BRAND.md` is strictly for editing and visual guide only).

---

## Step 2: Parse `/input`
Classify everything the user provided after `/input` into four buckets (any combination is valid):
- **Channel `@handles` / URLs**: Competitors to scan for recent outliers.
- **Seed Keywords**: Phrases to test for search demand & autocomplete.
- **Video URLs**: Specific videos to deconstruct for hook, transcript, and comment gaps.
- **Raw Thoughts**: Personal rants, shower thoughts, or specific angles to validate.

*(If `/input` was invoked with no arguments, ask the user what videos, channels, keywords, or thoughts they want to feed in.)*

---

## Step 3: 5-Stage Auto-Research (`tools/yt.py` + `tools/yt.db`)
Run all 5 stages before proposing angles:

1. **Semantic Graph Check (`ABOUT.md`)**:
   - Filter every candidate topic against `ABOUT.md` to keep the channel inside a single topical graph (protecting the Rule of 33 / 50-Video Horizon). Drop or flag off-niche tangents.

2. **Demand & Velocity Filter (`yt.py` with `--json`)**:
   - **Channels**: `.venv/bin/python tools/yt.py outliers "<handle_or_url>" --limit 15 --json` — look for `>= 5x–20x` baseline multipliers, `>50 VPH` (recent) or `>20 VPH` (evergreen).
   - **Video URLs**: Pivot to the source video's channel via `.venv/bin/python tools/yt.py outliers "<channel_handle_or_url>" --limit 15 --json` to verify whether the reference video is a true `5x–20x` outlier for that creator or just their normal baseline.
   - **Keywords / Raw Thoughts**: `.venv/bin/python tools/yt.py suggest "<keyword>" --json` and `.venv/bin/python tools/yt.py search "<keyword>" --limit 8 --json`.
   - **3-Competitor Proof Rule**: Check whether **at least 3 separate channels** have proven demand on the core theme. If `< 3` proven competitors are found, do **not** auto-reject—flag the concept as **`[Unproven / Blue-Ocean]`** for the user to decide in Step 4.

3. **Comment-Gap Mining (`yt.py comments`)**:
   - Run `.venv/bin/python tools/yt.py comments "<video_url>" --limit 30 --json` on top-ranking / outlier reference videos.
   - Extract: **(a) Unanswered questions**, **(b) Viewer confusion points**, and **(c) Competitor errors or omissions**.
   - Run the **4-Question Pre-Flight Gate**:
     1. *What is the search intent?*
     2. *What are current videos missing?*
     3. *Can we explain/deliver it +10% better?*
     4. *Will someone actually click this?*

4. **Structural Deconstruction (`yt.py transcript`, optional `yt.py watch`)**:
   - Run `.venv/bin/python tools/yt.py transcript "<video_url>" --json` on **3–4 top reference URLs**, capping inspection at **max 1,500 words per transcript** (focus on the opening 60s + key section transitions) to extract:
     - **15-Second Congruence**: How the title/thumbnail promise is paid off in the first 15 seconds.
     - **Causal Spine**: Where the script uses *Therefore / But* tension loops instead of flat *"and then"* lists.
     - **Timestamped Format Blueprint**: Extract a reusable structure template: `Hook (0–3s / 0–10s) → Setup → Beats → Pattern Interrupts → Open Loops → Stakes → Payoff → CTA`.
   - *(On-Demand Only)* Keep Step 3 transcript-only by default; run `.venv/bin/python tools/yt.py watch "<video_url>"` only when visual pacing or format study is specifically needed (`tools/watch/<video_id>/sheets/`).

5. **Anti-Slop Packaging Prep**:
   - Draft a starting **Narrator POV** (unfiltered opinion), **Stakes** (what goes wrong if ignored), and **Show/Series Premise** (if applicable) from the research gaps to seed the Grill.

---

## Step 4: Propose 3–5 Ranked Angles
Synthesize the 5-stage research against `ABOUT.md` and present **3–5 concrete video concepts**. For each concept, show:
- **Working Title** & **Validation Tag** (`[3-Competitor Proof]` or `[Unproven / Blue-Ocean]`)
- **Outlier / Demand Proof** (VPH, multiplier, or autocomplete signal + clickable YouTube URLs `[Channel/Title](https://www.youtube.com/watch?v=...)`, never raw video IDs)
- **Comment Gap** (unanswered questions, confusion, or competitor omissions)
- **Hook & Spine Note** (15s promise + core *Therefore/But* tension)
- **Why It Fits `<channel-name>`** (aligned with `ABOUT.md`)

---

## Step 5: The Grill (Hybrid Humanizer Loop)
1. **Pick Angle(s)**: Ask the user via `ask_question` which proposed angle(s) to develop (allow multi-select if batching; let them decide whether to proceed on any `[Unproven / Blue-Ocean]` angle or pivot).
2. **3-Question Grill** (ask **one at a time** via `ask_question`, always providing a `(Recommended)` option seeded from Stage 5 + `ABOUT.md`):
   - **Q1 — Narrator Opinion / POV**: *"What do existing videos get wrong, sugarcoat, or miss about this?"*
   - **Q2 — Stakes**: *"What goes wrong for the viewer if they ignore this or keep doing it the old way?"*
   - **Q3 — Human Story / Metaphor**: *"What real experience, failure, or concrete metaphor anchors this so it doesn't sound like AI?"*

---

## Step 6: Review Card, `research.md` & Save to Google Sheets
1. **Review Gate**: Display a compact **Review Card** for the grilled idea:
   - **Tab**: `<channel-slug>`
   - **Folder**: `channels/<channel-slug>/videos/<video-slug>/`
   - **Date**: `YYYY-MM-DD`
   - **Title** & **Working Hook**
   - **Outlier Proof** (with full YouTube URLs) & **Comment Gap**
   - **Narrator POV**, **Stakes**, & **Human Story**
   - **Status**: `Approved`
2. Ask for explicit confirmation (`Save to Google Sheets & research.md` vs. `Tweak`).
3. **Persist Local Video Folder**:
   - Write `channels/<channel-slug>/videos/<video-slug>/research.md` containing:
     - Approved Title, Working Hook, and Date
     - Full `yt.py` Outlier/VPH/Search proof & reference URLs
     - Mined Comment Gaps (unanswered questions, confusion, competitor omissions)
     - 4-Question Pre-Flight Gate answers
     - Reference Transcript Notes (15s congruence, *Therefore / But* causal beats, and **Timestamped Format Blueprint**)
     - The 3 Grill answers (`Narrator POV`, `Stakes`, `Human Story / Metaphor`)
4. **Save via `gsheets` CLI (Optional — if `GOOGLE_SHEET_ID` is set in `.env`)**:
   - Read `GOOGLE_SHEET_ID` from `.env`. If set, ensure a tab named `<channel-slug>` exists with the 11-column Channel Management header:
     `# | Created | Pillar | Title | Thumbnail Concept | Status | Target Date | Duration | YouTube URL | 7d Views / CTR | Folder`
   - Append the confirmed row (`<next_num>, YYYY-MM-DD, <Pillar>, <Title>, <Thumbnail Concept>, Approved, , , , , channels/<channel-slug>/videos/<video-slug>/`) — never put unescaped `|` characters inside `gsheets mutate append` cells (since `|` splits rows). All deep Grill/research notes stay inside `research.md`.
   - If `GOOGLE_SHEET_ID` is not configured, `research.md` serves as the local source of truth.
