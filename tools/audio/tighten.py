"""Tighten silence gaps, normalize loudness to -14 LUFS (2-pass linear), and remap word timestamps."""

import argparse
import difflib
import json
import os
import re
import subprocess
import tempfile


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower())


def cadence_beats(words_in: str, cadence_path: str) -> list:
    if not cadence_path or not os.path.exists(cadence_path):
        return []
    with open(words_in, encoding="utf8") as f:
        said = [w for s in json.load(f) for w in s["words"]]
    with open(cadence_path, encoding="utf8") as f:
        cadence_txt = f.read()
    script, marks = [], []
    for i, chunk in enumerate(re.split(r'<break time="([\d.]+)s"\s*/>', cadence_txt)):
        if i % 2:
            marks.append((len(script) - 1, float(chunk)))
        else:
            script += [n for n in map(norm, chunk.split()) if n]
    blocks = difflib.SequenceMatcher(None, script, [norm(w["w"]) for w in said], autojunk=False).get_matching_blocks()
    beats = []
    for at, amt in marks:
        hit = [b for b in blocks if b.size and b.a <= at]
        if hit:
            beats.append((said[hit[-1].b + min(at - hit[-1].a, hit[-1].size - 1)]["e"], amt))
    print(f"{len(beats)} cadence beats ({len(marks)} in script)")
    return beats


def parse_loudnorm_stats(stderr: str) -> dict | None:
    """Extract the JSON summary emitted by ffmpeg loudnorm print_format=json."""
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, flags=re.S)
    if not matches:
        return None
    try:
        stats = json.loads(matches[-1])
        float(stats["input_i"])
        return stats
    except (ValueError, KeyError, json.JSONDecodeError):
        return None


def tighten_audio(
    src: str = "voice.mp3",
    words_in: str = "words.json",
    out_wav: str = "voice_tight.wav",
    out_words: str = "words_tight.json",
    out_cuts: str = "cuts.json",
    cadence_path: str = "voiceover_cadence.txt",
    max_gap: float = 0.30,
    keep_gap: float = 0.22,
    holds: dict | None = None,
    two_pass: bool = True,
) -> float:
    """Shorten long gaps, normalize audio, and output tightened WAV + remapped JSON."""
    holds = holds or {}
    beats = cadence_beats(words_in, cadence_path)
    log = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", src, "-af", f"silencedetect=n=-34dB:d={max_gap}", "-f", "null", "-"],
        capture_output=True,
        text=True,
    ).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    dur = float(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )

    # Keep speech segments with KEEP/2 padding around shortened pauses
    segs = []
    cur = 0.0
    for s, e in zip(st, en):
        if s < 0.05:
            cur = max(0.0, e - 0.05)
            continue
        if e >= dur - 0.01:
            segs.append((cur, min(dur, s + 0.25)))
            cur = None
            break
        keep = next((min(amt, e - s) for t, amt in beats if s - 0.3 <= t <= e), keep_gap)
        segs.append((cur, s + keep / 2))
        cur = e - keep / 2
    if cur is not None:
        segs.append((cur, dur))
    if not segs:
        segs = [(0.0, dur)]

    pieces = []
    t = 0.0
    mp = []
    for a, b in segs:
        mp.append((a, b, t))
        pieces.append(("a", a, b))
        t += b - a
        for h, amt in holds.items():
            if a < h <= b + 0.3 and not any(p[0] == "s" and p[3] == h for p in pieces):
                pieces.append(("s", amt, 0, h))
                t += amt

    def remap(x: float) -> float:
        for a, b, n in mp:
            if a - 0.15 <= x <= b + 0.15:
                return round(n + min(max(x - a, 0.0), b - a), 3)
        best = min(mp, key=lambda m: min(abs(x - m[0]), abs(x - m[1])))
        return round(best[2] if x < best[0] else best[2] + best[1] - best[0], 3)

    filter_lines = []
    labels = []
    for i, p in enumerate(pieces):
        if p[0] == "a":
            seg_len = p[2] - p[1]
            if seg_len >= 0.04:
                fade_out_st = max(0.0, seg_len - 0.012)
                filter_lines.append(
                    f"[0:a]atrim={p[1]:.3f}:{p[2]:.3f},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:d=0.012,afade=t=out:st={fade_out_st:.3f}:d=0.012[p{i}]"
                )
            else:
                filter_lines.append(f"[0:a]atrim={p[1]:.3f}:{p[2]:.3f},asetpts=PTS-STARTPTS[p{i}]")
        else:
            filter_lines.append(f"anullsrc=r=44100:cl=stereo,atrim=0:{p[1]}[p{i}]")
        labels.append(f"[p{i}]")

    for p_out in (out_wav, out_words, out_cuts):
        os.makedirs(os.path.dirname(os.path.abspath(p_out)), exist_ok=True)

    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf8") as tf:
        filter_script = tf.name
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tw:
        tmp_concat_wav = tw.name

    try:
        concat_expr = "".join(labels) + f"concat=n={len(pieces)}:v=0:a=1,aresample=48000[o]"
        with open(filter_script, "w", encoding="utf8") as f:
            f.write(";\n".join(filter_lines + [concat_expr]))

        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", src, "-/filter_complex", filter_script, "-map", "[o]", "-ar", "48000", tmp_concat_wav],
            check=True,
        )

        stats = None
        if two_pass:
            measure = subprocess.run(
                ["ffmpeg", "-hide_banner", "-i", tmp_concat_wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"],
                capture_output=True,
                text=True,
            )
            stats = parse_loudnorm_stats(measure.stderr)

        if stats and stats.get("input_i") not in ("-inf", None):
            ln_filter = (
                f"loudnorm=I=-14:TP=-1.5:LRA=9:"
                f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
                f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
                f"offset={stats['target_offset']}:linear=true"
            )
        else:
            ln_filter = "loudnorm=I=-14:TP=-1.5:LRA=9"

        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", tmp_concat_wav, "-af", ln_filter, "-ar", "48000", out_wav],
            check=True,
        )
    finally:
        for tmp_path in (filter_script, tmp_concat_wav):
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    with open(words_in, encoding="utf8") as f:
        d = json.load(f)
    for s in d:
        for w in s["words"]:
            w["s"] = remap(w["s"])
            w["e"] = remap(w["e"])
        s["start"] = s["words"][0]["s"]
        s["end"] = s["words"][-1]["e"]

    with open(out_words, "w", encoding="utf8") as f:
        json.dump(d, f, indent=1)
    with open(out_cuts, "w", encoding="utf8") as f:
        json.dump({"segments_kept": segs, "holds": holds, "map": mp}, f, indent=1)

    print(f"orig {dur:.1f}s -> new {t:.1f}s, {max(0, len(segs) - 1)} pauses shortened")
    return round(t, 3)


def main() -> None:
    parser = argparse.ArgumentParser(description="Trim silences, 2-pass normalize to -14 LUFS, and remap word timestamps")
    parser.add_argument("--in", dest="src", default="voice.mp3", help="Input raw audio file")
    parser.add_argument("--words", default="words.json", help="Input Whisper words JSON")
    parser.add_argument("--out-wav", default="voice_tight.wav", help="Output tightened WAV path")
    parser.add_argument("--out-words", default="words_tight.json", help="Output remapped words JSON")
    parser.add_argument("--out-cuts", default="cuts.json", help="Output cuts map JSON")
    parser.add_argument("--cadence", default="voiceover_cadence.txt", help="Optional cadence break script")
    parser.add_argument("--max-gap", type=float, default=0.30, help="Shorten pauses longer than this (s)")
    parser.add_argument("--keep-gap", type=float, default=0.22, help="Remaining pause length (s)")
    parser.add_argument("--one-pass", action="store_true", help="Use single-pass loudnorm instead of 2-pass linear")
    args = parser.parse_args()

    tighten_audio(
        src=args.src,
        words_in=args.words,
        out_wav=args.out_wav,
        out_words=args.out_words,
        out_cuts=args.out_cuts,
        cadence_path=args.cadence,
        max_gap=args.max_gap,
        keep_gap=args.keep_gap,
        two_pass=not args.one_pass,
    )


if __name__ == "__main__":
    main()
