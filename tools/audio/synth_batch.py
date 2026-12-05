"""Synthesize, transcribe, and 2-pass tighten audio batches with Kokoro-82M.

Outputs per batch inside audio/batches/:
  b0N.wav               raw Kokoro synthesis
  b0N_words.json        raw Whisper word timestamps
  b0N_tight.wav         silence-trimmed, 2-pass -14 LUFS 48kHz WAV
  b0N_words_tight.json  batch-local remapped word timestamps
  b0N_cuts.json         silence cut map

Also updates audio/batches/index.json cumulative offsets and rebuilds combined
audio/words_tight.json (sequence-time shifted) so align_text.py and manifest.py
stay synchronized with the A1 timeline.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

AUDIO_DIR = Path(__file__).resolve().parent
if str(AUDIO_DIR) not in sys.path:
    sys.path.insert(0, str(AUDIO_DIR))

from kokoro_tts import synthesize
from tighten import tighten_audio
from transcribe import transcribe_audio


def wav_duration(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as w:
        return round(w.getnframes() / float(w.getframerate()), 3)


def find_brand_md(start_dir: Path) -> Path | None:
    """Walk upward up to 6 parent directories looking for BRAND.md."""
    cur = start_dir.resolve()
    for _ in range(6):
        candidate = cur / "BRAND.md"
        if candidate.exists():
            return candidate
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


def read_brand_kokoro(brand_path: Path | None) -> tuple[str, float]:
    """Read Kokoro voice and speed from channel BRAND.md if present."""
    voice, speed = "am_liam", 1.08
    if not brand_path or not brand_path.exists():
        return voice, speed
    txt = brand_path.read_text(encoding="utf8")
    m_v = re.search(r"Kokoro(?:-82M)?\s*(?:Voice)?[^`\n]*`([a-z]{2}_[a-z0-9_]+)`", txt, flags=re.I)
    if m_v:
        voice = m_v.group(1)
    m_s = re.search(r"(?:Kokoro\s+Speed|speed)\s*:?\s*`?([\d.]+)`?", txt, flags=re.I)
    if m_s:
        speed = float(m_s.group(1))
    return voice, speed


def recompute_offsets_and_words(batches_dir: Path, combined_words_out: Path) -> dict:
    """Recompute cumulative sequence offsets across contiguous done batches and emit combined words_tight.json."""
    index_path = batches_dir / "index.json"
    data = json.loads(index_path.read_text(encoding="utf8"))
    gap_s = float(data.get("gap_s", 0.20))

    offset = 0.0
    contiguous = True
    combined_segs = []

    for entry in data["batches"]:
        tight_wav = batches_dir / entry["wav_file"]
        words_file = batches_dir / entry["words_file"]
        if entry.get("status") == "done" and tight_wav.exists() and words_file.exists():
            dur = entry.get("duration_s") or wav_duration(tight_wav)
            entry["duration_s"] = round(float(dur), 3)
            if contiguous:
                entry["offset_s"] = round(offset, 3)
                segs = json.loads(words_file.read_text(encoding="utf8"))
                for s in segs:
                    shifted_words = [
                        {
                            "w": w["w"],
                            "s": round(w["s"] + offset, 3),
                            "e": round(w["e"] + offset, 3),
                        }
                        for w in s.get("words", [])
                    ]
                    if shifted_words:
                        combined_segs.append({
                            "start": shifted_words[0]["s"],
                            "end": shifted_words[-1]["e"],
                            "text": s.get("text", ""),
                            "batch": entry["batch"],
                            "words": shifted_words,
                        })
                offset += entry["duration_s"] + gap_s
            else:
                entry["offset_s"] = None
        else:
            entry["status"] = "pending"
            entry["duration_s"] = None
            entry["offset_s"] = None
            contiguous = False

    index_path.write_text(json.dumps(data, indent=2), encoding="utf8")
    combined_words_out.parent.mkdir(parents=True, exist_ok=True)
    combined_words_out.write_text(json.dumps(combined_segs, indent=1), encoding="utf8")
    return data


def concat_batches_to_wav(batches_dir: Path, index_data: dict, out_wav: Path) -> None:
    """Concatenate all contiguous done batches with inter-batch gap silence into a single 48kHz WAV."""
    done = [b for b in index_data["batches"] if b.get("status") == "done" and b.get("offset_s") is not None]
    if not done:
        raise SystemExit("No contiguous done batches to concatenate.")
    gap_s = float(index_data.get("gap_s", 0.20))

    inputs = []
    filters = []
    labels = []
    for i, b in enumerate(done):
        inputs.extend(["-i", str(batches_dir / b["wav_file"])])
        labels.append(f"[{i}:a]")
        if i < len(done) - 1 and gap_s > 0.001:
            g_label = f"[g{i}]"
            filters.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{gap_s:.3f}{g_label}")
            labels.append(g_label)

    concat_line = "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
    filter_complex = ";".join(filters + [concat_line]) if filters else concat_line
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[out]", "-ar", "48000", str(out_wav)],
        check=True,
    )
    print(f"Concatenated {len(done)} batches -> {out_wav} ({wav_duration(out_wav):.2f}s)")


def process_batch(entry: dict, batches_dir: Path, voice: str, speed: float, lang: str) -> None:
    label = entry["label"]
    txt_path = batches_dir / entry["text_file"]
    raw_wav = batches_dir / f"{label}.wav"
    raw_words = batches_dir / f"{label}_words.json"
    tight_wav = batches_dir / entry["wav_file"]
    tight_words = batches_dir / entry["words_file"]
    cuts_file = batches_dir / f"{label}_cuts.json"

    text = txt_path.read_text(encoding="utf8").strip()
    if not text:
        raise ValueError(f"Batch text file is empty: {txt_path}")

    print(f"\n=== Batch {entry['batch']} ({label}: scenes {entry['scene_ids'][0]}..{entry['scene_ids'][-1]}) ===")
    synthesize(text=text, voice=voice, speed=speed, lang=lang, out_path=str(raw_wav))
    transcribe_audio(str(raw_wav), out_path=str(raw_words))
    new_dur = tighten_audio(
        src=str(raw_wav),
        words_in=str(raw_words),
        out_wav=str(tight_wav),
        out_words=str(tight_words),
        out_cuts=str(cuts_file),
        cadence_path="",
        two_pass=True,
    )
    entry["status"] = "done"
    entry["duration_s"] = new_dur


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Kokoro TTS + Whisper timestamps + tightened WAV batch-by-batch")
    ap.add_argument("--batches-dir", default="batches", help="Directory containing index.json and b0N.txt")
    ap.add_argument("--batch", type=int, action="append", help="Specific batch number(s) to synthesize (e.g. --batch 1)")
    ap.add_argument("--from", dest="from_batch", type=int, help="Start batch number (inclusive)")
    ap.add_argument("--to", dest="to_batch", type=int, help="End batch number (inclusive)")
    ap.add_argument("--all", action="store_true", help="Synthesize all pending batches (or all with --force)")
    ap.add_argument("--force", action="store_true", help="Re-synthesize batches even if already marked done")
    ap.add_argument("--brand", default=None, help="Optional path to BRAND.md for default voice/speed")
    ap.add_argument("--voice", default=None, help="Kokoro voice ID (reads BRAND.md or defaults to am_liam)")
    ap.add_argument("--speed", type=float, default=None, help="Kokoro speed multiplier (reads BRAND.md or defaults to 1.08)")
    ap.add_argument("--lang", default=None, help="Kokoro lang_code (defaults to first letter of voice)")
    ap.add_argument("--words-out", default="words_tight.json", help="Combined shifted words JSON output path")
    ap.add_argument("--concat", action="store_true", help="Also stitch contiguous done batches into voice_tight.wav")
    ap.add_argument("--concat-out", default="voice_tight.wav", help="Combined WAV output path if --concat is set")
    args = ap.parse_args()

    batches_dir = Path(args.batches_dir).resolve()
    index_path = batches_dir / "index.json"
    if not index_path.exists():
        raise SystemExit(f"Missing {index_path}. Run tools/audio/batch_vo.py first.")

    brand_path = Path(args.brand).resolve() if args.brand else find_brand_md(batches_dir)
    brand_voice, brand_speed = read_brand_kokoro(brand_path)
    voice = args.voice or brand_voice
    speed = args.speed if args.speed is not None else brand_speed
    lang = args.lang or (voice[0] if voice and voice[0] in ("a", "b") else "a")

    data = json.loads(index_path.read_text(encoding="utf8"))
    target_nums = set(args.batch or [])
    if args.from_batch is not None or args.to_batch is not None:
        lo = args.from_batch or 1
        hi = args.to_batch or max(b["batch"] for b in data["batches"])
        target_nums.update(range(lo, hi + 1))

    if not target_nums and not args.all:
        # Default: next single pending batch
        next_pending = next((b["batch"] for b in data["batches"] if b.get("status") != "done"), None)
        if next_pending is None:
            print("All batches already done. Pass --batch N --force to re-synthesize a specific batch.")
        else:
            target_nums.add(next_pending)

    for entry in data["batches"]:
        bnum = entry["batch"]
        should_run = (args.all and (args.force or entry.get("status") != "done")) or (bnum in target_nums)
        if should_run:
            process_batch(entry, batches_dir=batches_dir, voice=voice, speed=speed, lang=lang)
            index_path.write_text(json.dumps(data, indent=2), encoding="utf8")

    words_out = Path(args.words_out)
    if not words_out.is_absolute():
        words_out = Path.cwd() / words_out
    updated = recompute_offsets_and_words(batches_dir, words_out)

    done_count = sum(1 for b in updated["batches"] if b.get("status") == "done")
    total_dur = sum(float(b["duration_s"]) for b in updated["batches"] if b.get("status") == "done" and b.get("duration_s"))
    print(f"\nBatches done: {done_count}/{len(updated['batches'])} | Total tightened VO: {total_dur:.2f}s | Words index -> {words_out}")

    if args.concat:
        concat_out = Path(args.concat_out)
        if not concat_out.is_absolute():
            concat_out = Path.cwd() / concat_out
        concat_batches_to_wav(batches_dir, updated, concat_out)


if __name__ == "__main__":
    main()
