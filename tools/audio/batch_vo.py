"""Split script.md into ~35s scene-aligned voiceover batch text files (b01.txt .. bNN.txt)."""

import argparse
import json
import os
import re
from pathlib import Path


def strip_non_spoken(text: str) -> str:
    """Remove Claims & Sources, markdown headings, and horizontal rules."""
    body = text.split("## Claims & Sources")[0]
    body = re.sub(r"^#+.*$", "", body, flags=re.M)
    body = re.sub(r"^---+$", "", body, flags=re.M)
    return body


def parse_script_scenes(script_path: str) -> list[dict]:
    """Extract ordered [SCENE] blocks and their clean spoken text."""
    text = strip_non_spoken(Path(script_path).read_text(encoding="utf8"))
    parts = re.split(r"(\[SCENE(?:\s*\([^)]+\))?\s*:[^\]]+\])", text)
    scenes = []
    for i in range(1, len(parts), 2):
        spoken = re.sub(r"\*\*|__|#+\s*|\*", "", parts[i + 1] if i + 1 < len(parts) else "").strip()
        spoken = re.sub(r"\n{3,}", "\n\n", spoken)
        words = [w for w in spoken.split() if w.strip()]
        scenes.append({
            "scene_id": f"{(i // 2) + 1:02d}",
            "spoken": spoken,
            "word_count": len(words),
        })
    return scenes


def group_batches(
    scenes: list[dict],
    target_seconds: float = 35.0,
    wpm: float = 165.0,
    manifest_path: str | None = None,
) -> list[list[dict]]:
    """Group scenes by existing manifest batch assignments or by target word budget."""
    if manifest_path and os.path.exists(manifest_path):
        manifest = json.loads(Path(manifest_path).read_text(encoding="utf8"))
        by_id = {m["scene_id"]: int(m.get("batch", 1)) for m in manifest}
        buckets: dict[int, list[dict]] = {}
        for sc in scenes:
            bnum = by_id.get(sc["scene_id"], max(buckets.keys(), default=1))
            buckets.setdefault(bnum, []).append(sc)
        return [buckets[k] for k in sorted(buckets)]

    target_words = max(25, round(target_seconds * (wpm / 60.0)))
    groups: list[list[dict]] = []
    cur: list[dict] = []
    cur_words = 0
    for sc in scenes:
        if cur and cur_words + sc["word_count"] > target_words and cur_words >= target_words * 0.65:
            groups.append(cur)
            cur = [sc]
            cur_words = sc["word_count"]
        else:
            cur.append(sc)
            cur_words += sc["word_count"]
    if cur:
        groups.append(cur)
    return groups


def build_batches(
    script_path: str,
    out_dir: str = "batches",
    target_seconds: float = 35.0,
    wpm: float = 165.0,
    gap_s: float = 0.20,
    manifest_path: str | None = None,
) -> dict:
    """Write b01.txt .. bNN.txt and index.json into out_dir."""
    scenes = parse_script_scenes(script_path)
    if not scenes:
        raise SystemExit(f"No [SCENE: ...] blocks found in {script_path}")

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    index_file = out_path / "index.json"

    prev_by_label: dict[str, dict] = {}
    if index_file.exists():
        old = json.loads(index_file.read_text(encoding="utf8"))
        prev_by_label = {b["label"]: b for b in old.get("batches", [])}

    groups = group_batches(scenes, target_seconds=target_seconds, wpm=wpm, manifest_path=manifest_path)
    batches_meta = []
    running_offset = 0.0

    for idx, grp in enumerate(groups, start=1):
        label = f"b{idx:02d}"
        text_name = f"{label}.txt"
        text_body = "\n\n".join(s["spoken"] for s in grp if s["spoken"]).strip() + "\n"
        (out_path / text_name).write_text(text_body, encoding="utf8")

        wc = sum(s["word_count"] for s in grp)
        est_dur = round(wc / (wpm / 60.0), 2)

        old_entry = prev_by_label.get(label, {})
        old_scene_ids = old_entry.get("scene_ids")
        new_scene_ids = [s["scene_id"] for s in grp]
        # Keep existing audio metadata only if scene membership is unchanged and tight WAV exists
        tight_wav = out_path / f"{label}_tight.wav"
        unchanged = (old_scene_ids == new_scene_ids) and tight_wav.exists() and old_entry.get("status") == "done"

        dur_s = old_entry.get("duration_s") if unchanged else None
        status = "done" if unchanged else "pending"
        offset_s = round(running_offset, 3) if status == "done" else None
        if status == "done" and dur_s is not None:
            running_offset += float(dur_s) + gap_s

        batches_meta.append({
            "batch": idx,
            "label": label,
            "scene_ids": new_scene_ids,
            "word_count": wc,
            "est_duration_s": est_dur,
            "text_file": text_name,
            "wav_file": f"{label}_tight.wav",
            "words_file": f"{label}_words_tight.json",
            "status": status,
            "duration_s": dur_s,
            "offset_s": offset_s,
        })

    payload = {
        "version": 1,
        "script": os.path.relpath(os.path.abspath(script_path), out_path.resolve()),
        "gap_s": gap_s,
        "wpm_estimate": wpm,
        "batches": batches_meta,
    }
    index_file.write_text(json.dumps(payload, indent=2), encoding="utf8")
    print(f"Split {len(scenes)} scenes into {len(batches_meta)} batches in {out_path}/ (index.json)")
    return payload


def main() -> None:
    ap = argparse.ArgumentParser(description="Split script.md into ~35s scene-aligned VO batch files")
    ap.add_argument("--script", required=True, help="Path to script.md")
    ap.add_argument("--out-dir", default="batches", help="Output batches folder (default: batches)")
    ap.add_argument("--manifest", default=None, help="Optional existing manifest.json to match batch groupings")
    ap.add_argument("--target-seconds", type=float, default=35.0, help="Target batch duration in seconds")
    ap.add_argument("--wpm", type=float, default=165.0, help="Estimated speaking rate in words/min")
    ap.add_argument("--gap", type=float, default=0.20, help="Sequence gap between batches on A1 (seconds)")
    args = ap.parse_args()

    build_batches(
        script_path=args.script,
        out_dir=args.out_dir,
        target_seconds=args.target_seconds,
        wpm=args.wpm,
        gap_s=args.gap,
        manifest_path=args.manifest,
    )


if __name__ == "__main__":
    main()
