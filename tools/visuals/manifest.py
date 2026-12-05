#!/usr/bin/env python3
"""Scaffold or update visuals/manifest.json from script.md and audio/batches/index.json or words_tight.json."""
import argparse
import difflib
import json
import os
import re
from pathlib import Path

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


def _align_slice(scenes, flat_words, offset_s=0.0):
    """Align a contiguous slice of scenes against a flat word list, adding offset_s."""
    if not flat_words:
        return
    said = [norm(w["w"]) for w in flat_words]
    cursor = 0
    for sc in scenes:
        n = len(sc["words"])
        if n == 0 or cursor >= len(flat_words):
            end_val = round(flat_words[min(cursor, len(flat_words) - 1)]["e"] + offset_s, 2)
            sc["start_s"] = end_val
            sc["end_s"] = end_val
            sc["duration_s"] = 0.0
            continue
        window = said[cursor : cursor + max(n * 2, 30)]
        sm = difflib.SequenceMatcher(None, sc["words"], window, autojunk=False)
        blocks = [b for b in sm.get_matching_blocks() if b.size > 0]
        if blocks:
            s_idx = cursor + blocks[0].b
            e_idx = min(len(flat_words) - 1, cursor + blocks[-1].b + blocks[-1].size - 1)
            sc["start_s"] = round(flat_words[s_idx]["s"] + offset_s, 2)
            sc["end_s"] = round(flat_words[e_idx]["e"] + offset_s, 2)
            cursor = e_idx + 1
        else:
            e_idx = min(len(flat_words) - 1, cursor + n - 1)
            sc["start_s"] = round(flat_words[cursor]["s"] + offset_s, 2)
            sc["end_s"] = round(flat_words[e_idx]["e"] + offset_s, 2)
            cursor = e_idx + 1
        sc["duration_s"] = round(max(0.0, sc["end_s"] - sc["start_s"]), 2)
        sc["audio_ready"] = True


def align_timestamps(scenes, words_path):
    if not words_path or not os.path.exists(words_path):
        return scenes
    segs = json.load(open(words_path, encoding="utf8"))
    flat = [w for s in segs for w in s["words"]]
    _align_slice(scenes, flat, offset_s=0.0)
    return scenes


def align_from_batches_index(scenes, index_path):
    """Assign batches from audio/batches/index.json and align each ready batch from its local words JSON."""
    idx_file = Path(index_path)
    idx_data = json.loads(idx_file.read_text(encoding="utf8"))
    batches_dir = idx_file.parent
    by_id = {sc["scene_id"]: sc for sc in scenes}

    for b in idx_data.get("batches", []):
        bnum = int(b["batch"])
        group = [by_id[sid] for sid in b.get("scene_ids", []) if sid in by_id]
        for sc in group:
            sc["batch"] = bnum
            sc["audio_ready"] = False
            sc["start_s"] = None
            sc["end_s"] = None
            sc["duration_s"] = 0.0

        words_file = batches_dir / b.get("words_file", "")
        offset_s = b.get("offset_s")
        if b.get("status") == "done" and offset_s is not None and words_file.exists():
            segs = json.loads(words_file.read_text(encoding="utf8"))
            flat = [w for s in segs for w in s.get("words", [])]
            _align_slice(group, flat, offset_s=float(offset_s))
    return scenes


def assign_batches(manifest, target_s=35.0):
    batch = 1
    first_start = manifest[0]["start_s"] if manifest and manifest[0].get("start_s") is not None else 0.0
    batch_start = first_start
    for item in manifest:
        if item.get("batch_preset"):
            continue
        s_val = item.get("start_s")
        e_val = item.get("end_s")
        if s_val is not None and e_val is not None and e_val - batch_start > target_s and s_val > batch_start:
            batch += 1
            batch_start = s_val
        item["batch"] = batch
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--words", default="../audio/words_tight.json")
    ap.add_argument("--batches-index", default="../audio/batches/index.json")
    ap.add_argument("--out", default="manifest.json")
    ap.add_argument("--batch-seconds", type=float, default=35.0)
    ap.add_argument("--preserve-existing", action="store_true", help="Keep curated source_type/spec/file/status from existing manifest.json")
    args = ap.parse_args()

    scenes = parse_script(args.script)
    used_batches_index = bool(args.batches_index and os.path.exists(args.batches_index))
    if used_batches_index:
        align_from_batches_index(scenes, args.batches_index)
    else:
        align_timestamps(scenes, args.words)

    existing_by_id = {}
    if args.preserve_existing and os.path.exists(args.out):
        for old in json.load(open(args.out, encoding="utf8")):
            existing_by_id[old["scene_id"]] = old

    manifest = []
    for sc in scenes:
        wc = len(sc["words"])
        dur = sc.get("duration_s", 0.0)
        warn = []
        if wc > 15:
            warn.append(f"{wc} words (>15)")
        if dur and dur > 6.0:
            warn.append(f"{dur:.1f}s (>6s)")

        old = existing_by_id.get(sc["scene_id"], {})
        entry = {
            "batch": sc.get("batch", 1),
            "scene_id": sc["scene_id"],
            "start_s": sc.get("start_s"),
            "end_s": sc.get("end_s"),
            "duration_s": dur,
            "word_count": wc,
            "audio_ready": sc.get("audio_ready", sc.get("start_s") is not None),
            "beat_warning": ", ".join(warn) if warn else "",
            "scene_type": old.get("scene_type", sc["scene_type"]),
            "scene_style": old.get("scene_style", sc["scene_style"]),
            "cue": old.get("cue", sc["cue"]),
            "spoken_preview": sc["spoken"][:120],
            "source_type": old.get("source_type", "TBD"),
            "spec": old.get("spec", ""),
            "file": old.get("file", ""),
            "status": old.get("status", "pending"),
        }
        if used_batches_index:
            entry["batch_preset"] = True
        manifest.append(entry)

    if not used_batches_index:
        assign_batches(manifest, args.batch_seconds)
    for item in manifest:
        item.pop("batch_preset", None)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    json.dump(manifest, open(args.out, "w", encoding="utf8"), indent=2)
    flagged = sum(1 for m in manifest if m["beat_warning"])
    ready = sum(1 for m in manifest if m["audio_ready"])
    total_batches = max((m["batch"] for m in manifest), default=0)
    print(
        f"Wrote {len(manifest)} scenes ({total_batches} batches, {ready}/{len(manifest)} audio-ready) to {args.out}"
        + (f" ({flagged} scenes exceed 15 words / 6s)" if flagged else "")
    )


if __name__ == "__main__":
    main()
