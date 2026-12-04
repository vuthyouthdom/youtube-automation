#!/usr/bin/env python3
"""Scaffold visuals/manifest.json from script.md [SCENE (type/style): cue] and audio/words_tight.json."""
import argparse, difflib, json, os, re

VALID_SCENE_TYPES = {
    "stick_scene",
    "dialogue_scene",
    "diagram_scene",
    "inset_reaction",
    "meme_cutaway",
    "text_punch",
    "chapter_card",
    "red_x_slam",
}


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def strip_non_spoken(text):
    """Remove Claims & Sources, markdown headings, and horizontal rules before splitting scenes."""
    body = text.split("## Claims & Sources")[0]
    body = re.sub(r"^#+.*$", "", body, flags=re.M)
    body = re.sub(r"^---+$", "", body, flags=re.M)
    return body


def parse_cue_tag(raw_tag):
    """Parse '[SCENE (scene_type/style): cue]', '[SCENE (scene_type): cue]', or '[SCENE: cue]'."""
    m = re.match(r"^\[SCENE(?:\s*\(([^)]+)\))?\s*:\s*([^\]]+)\]$", raw_tag.strip(), flags=re.I)
    if not m:
        return "TBD", "TBD", raw_tag.strip()
    meta = (m.group(1) or "").strip().lower()
    cue = m.group(2).strip()
    if "/" in meta:
        stype, sstyle = [x.strip() for x in meta.split("/", 1)]
    else:
        stype, sstyle = meta, "TBD"
    if stype not in VALID_SCENE_TYPES:
        stype = "TBD"
    if not sstyle:
        sstyle = "TBD"
    return stype, sstyle, cue


def parse_script(script_path):
    text = strip_non_spoken(open(script_path, encoding="utf8").read())
    parts = re.split(r"(\[SCENE(?:\s*\([^)]+\))?\s*:[^\]]+\])", text)
    scenes = []
    # parts = [preamble, tag1, spoken1, tag2, spoken2, ...]
    for i in range(1, len(parts), 2):
        scene_type, scene_style, cue = parse_cue_tag(parts[i])
        spoken = re.sub(r"\*\*|__|#+\s*|\*", "", parts[i + 1] if i + 1 < len(parts) else "").strip()
        words = [norm(w) for w in spoken.split() if norm(w)]
        scenes.append({
            "scene_id": f"{(i // 2) + 1:02d}",
            "scene_type": scene_type,
            "scene_style": scene_style,
            "cue": cue,
            "spoken": spoken,
            "words": words,
        })
    return scenes


def align_timestamps(scenes, words_path):
    if not os.path.exists(words_path):
        return scenes
    segs = json.load(open(words_path, encoding="utf8"))
    flat = [w for s in segs for w in s["words"]]
    if not flat:
        return scenes
    said = [norm(w["w"]) for w in flat]
    cursor = 0
    for sc in scenes:
        n = len(sc["words"])
        if n == 0 or cursor >= len(flat):
            sc["start_s"] = round(flat[min(cursor, len(flat) - 1)]["e"], 2)
            sc["end_s"] = sc["start_s"]
            sc["duration_s"] = 0.0
            continue
        window = said[cursor : cursor + max(n * 2, 30)]
        sm = difflib.SequenceMatcher(None, sc["words"], window, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size > 0]
        if blocks:
            s_idx = cursor + blocks[0].b
            e_idx = min(len(flat) - 1, cursor + blocks[-1].b + blocks[-1].size - 1)
            sc["start_s"] = round(flat[s_idx]["s"], 2)
            sc["end_s"] = round(flat[e_idx]["e"], 2)
            cursor = e_idx + 1
        else:
            e_idx = min(len(flat) - 1, cursor + n - 1)
            sc["start_s"] = round(flat[cursor]["s"], 2)
            sc["end_s"] = round(flat[e_idx]["e"], 2)
            cursor = e_idx + 1
        sc["duration_s"] = round(max(0.0, sc["end_s"] - sc["start_s"]), 2)
    return scenes


def assign_batches(manifest, target_s=35.0):
    batch = 1
    batch_start = manifest[0]["start_s"] if manifest else 0.0
    for item in manifest:
        if item["end_s"] - batch_start > target_s and item["start_s"] > batch_start:
            batch += 1
            batch_start = item["start_s"]
        item["batch"] = batch
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--words", default="../audio/words_tight.json")
    ap.add_argument("--out", default="manifest.json")
    ap.add_argument("--batch-seconds", type=float, default=35.0)
    args = ap.parse_args()

    scenes = align_timestamps(parse_script(args.script), args.words)
    manifest = []
    for sc in scenes:
        wc = len(sc["words"])
        dur = sc.get("duration_s", 0.0)
        warn = []
        if wc > 15:
            warn.append(f"{wc} words (>15)")
        if dur > 6.0:
            warn.append(f"{dur:.1f}s (>6s)")
        manifest.append({
            "batch": 1,
            "scene_id": sc["scene_id"],
            "start_s": sc.get("start_s", 0.0),
            "end_s": sc.get("end_s", 0.0),
            "duration_s": dur,
            "word_count": wc,
            "beat_warning": ", ".join(warn) if warn else "",
            "scene_type": sc["scene_type"],
            "scene_style": sc["scene_style"],
            "cue": sc["cue"],
            "spoken_preview": sc["spoken"][:120],
            "source_type": "TBD",  # asset | scene_svg | programmatic | screenshot | archival | ai_image | motion_card | manual
            "spec": "",
            "file": "",
            "status": "pending",
        })
    assign_batches(manifest, args.batch_seconds)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump(manifest, open(args.out, "w", encoding="utf8"), indent=2)
    flagged = sum(1 for m in manifest if m["beat_warning"])
    total_batches = manifest[-1]["batch"] if manifest else 0
    print(f"Wrote {len(manifest)} scenes ({total_batches} batches @ ~{args.batch_seconds:.0f}s) to {args.out}" + (f" ({flagged} scenes exceed 15 words / 6s)" if flagged else ""))


if __name__ == "__main__":
    main()
