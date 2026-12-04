# Workflow: `/script` — Retention Script Architecture

Converts an `Approved` video folder (`research.md` + `ABOUT.md`) into a production-ready **`script.md`** (with `[SCENE]` visual cues) and **`vo.txt`** (clean spoken-only voiceover), then updates the Master Google Sheet status to `Scripted`.

```
[1. Select Channel & Video] ──► [2. Load ABOUT.md + research.md]
                                                 │
                                                 ▼
[5. Save script.md + vo.txt & Update Sheet] ◄── [4. Quality Gates] ◄── [3. Draft Retention Script]
```

---

## Step 1: Channel & Video Selection
1. List folders inside `channels/` and ask the user via `ask_question` which `<channel-slug>` to target.
2. Read **`channels/<channel-slug>/ABOUT.md` only** (do **not** load `BRAND.md`; `BRAND.md` is strictly for Phase 3+ editing & visuals).
3. List `Approved` videos from the `<channel-slug>` tab in the Master Google Sheet (`GOOGLE_SHEET_ID` from `.env`, if configured) or folders in `channels/<channel-slug>/videos/` that have `research.md` but no `script.md` yet, and ask which video to script.

---

## Step 2: Load Context
1. Read `channels/<channel-slug>/videos/<video-slug>/research.md` (Grill answers, comment gaps, reference beats, proof) and proceed directly to drafting.

---

## Step 3: Draft Retention Script (Vault Mechanics)
Draft according to `ABOUT.md`'s **Target Length**, **Narrator Persona/POV**, **Show/Running Bits**, and **Hook/CTA Style**:

1. **Fix the "Last Dab" First**: Lock the final punchline/thesis before writing Scene 1.
2. **Opening 30–60s (15s Congruence + Promise-Proof-Plan)**:
   - **First 15s**: Immediately validate the Title & Working Hook promise—zero channel intros, logos, or greetings.
   - **Promise → Proof → Plan**: Confirm what they clicked for $\to$ crisp evidence/authority anchor $\to$ fast roadmap + **Stakes** (what goes wrong if ignored).
3. **Body Retention Engine**:
   - **Purge "And Then"**: Connect every beat with **Therefore** (consequence/context) and **But** (conflict/complication) loops.
   - **Scene-Level Grounding**: Anchor stories/examples in concrete scenes (Location, Action, Thought, Emotion, Dialogue) using the Grill's `Human Story`.
   - **POV, Humor & Running Bits**: Weave in the narrator's stance, recurring bits, and comedic tone from `ABOUT.md`. Where `ABOUT.md` specifies sarcasm/humor (~30% cadence), alternate 2–3 serious setup beats with a dry deadpan undercut, absurd hyperbole, or satirical roast — and use `...` / `—` punctuation for comedic TTS pause timing.
4. **Inline Scene Markers (`≤15 Words` Beat Rule)**:
   - Tag visual beat shifts in `script.md` with **`[SCENE (<type>): concrete meme/photo/text cue]`** every **10–15 spoken words (~2–4s)** matching the channel's visual archetype (`BRAND.md`, e.g., `text_punch`, `meme_card`, `meme_full`, `book_cover`, `red_x`, or scene library types if stick-figure).
   - Keep visual cues punchy and specific (never generic filler cues; leave exact hex/fonts to `BRAND.md`).

---

## Step 4: Retention & Anti-Slop Quality Gates
Before presenting the script, verify and fix:
- [ ] **Jagged Edge Check**: Spoken lines vary dynamically (2–5 word punches, 8–14 word context, 20–35+ word crescendos).
- [ ] **Single-Friend Register & Humor Cadence**: Conversational text-message syntax, zero broadcast/lecture prose, and matches `ABOUT.md`'s humor/sarcasm rhythm (~30% undercuts/roasts with clean beat punctuation).
- [ ] **Banned AI Slop Purge**: Zero occurrences of banned phrases listed in `ABOUT.md`.
- [ ] **Word Count Target**: Matches `ABOUT.md` Target Length (`~150 wpm`).
- [ ] **Visual Beat Cadence**: Every `[SCENE]` block stays at **≤15–20 spoken words** (or splits into two `[SCENE]` beats).
- [ ] **Claims & Sources Verification**: Every stat, date, quote, or factual claim is verified against `research.md` (or web search) and logged in a `## Claims & Sources` table/list at the bottom of `script.md` (never included in `vo.txt`).

---

## Step 5: Review, Save (`script.md` + `vo.txt`) & Update Sheet
1. Present the **Hook + Beat Outline** (or full draft) for quick confirmation/tweaks.
2. Write both files inside `channels/<channel-slug>/videos/<video-slug>/`:
   - `script.md`: Full structured script with `[SCENE: ...]` cues and section headers.
   - `vo.txt`: Clean spoken-only voiceover text (all `[SCENE]` tags, headers, and markdown stripped—ready for TTS or mic recording).
3. **Update Google Sheet (Optional — if `GOOGLE_SHEET_ID` is set in `.env`)**:
   - Update the video's `Status` cell (Column `F`) in `<channel-slug>` from `Approved` $\to$ `Scripted` (and optionally refine `Title` in `D` or `Thumbnail Concept` in `E`).
