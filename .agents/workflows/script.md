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
   - **POV & Running Bits**: Weave in the narrator's unfiltered stance and recurring callbacks from `ABOUT.md`.
4. **Inline Scene Markers (`≤15 Words` Beat Rule & 8 Scene Types / Styles)**:
   - Tag visual beat shifts in `script.md` with **`[SCENE (<scene_type>/<style>): concrete scene/prop/action note]`** (or `[SCENE (<scene_type>): ...]`) every **10–15 spoken words (~3–6s)** using the global library (`library/catalog.json` / `docs/scene-architecture.md`):
     - `stick_scene` (`environment_room`, `metaphor_action`, `mirror_self`, `crowd_audience`), `dialogue_scene` (`thought_bubble_clash`, `presenter_whiteboard`, `mentor_helper`), `diagram_scene` (`equation_compare`, `additive_bracket_list`, `chart_or_pie`, `hub_and_spokes`, `timeline_steps`, `blurred_box_zoom`), `inset_reaction` (`shrug_plus_float`, `presenter_plus_card`, `thought_bubble_meme`, `ken_burns_archival`, `screen_recording_zoom`), `meme_cutaway` (`centered_framed`, `blurred_broll_overlay`, `labeled_meme`), `text_punch` (`blunt_center`, `additive_word_build`, `sticky_header_stage`, `callout_pointer`), `chapter_card` (`hero_prop_card`, `signpost_card`, `held_sign_card`, `minimal_text_card`), `red_x_slam` (`slam_over_scene`, `strikethrough_text`, `thought_bubble_crossed`).
   - Describe **what happens inside the full scene** (never just a talking-head character expression or a split left/right layout; leave exact hex colors/fonts for `BRAND.md`).

---

## Step 4: Retention & Anti-Slop Quality Gates
Before presenting the script, verify and fix:
- [ ] **Jagged Edge Check**: Spoken lines vary dynamically (2–5 word punches, 8–14 word context, 20–35+ word crescendos).
- [ ] **Single-Friend Register**: Conversational text-message syntax, never broadcast/lecture prose.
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
