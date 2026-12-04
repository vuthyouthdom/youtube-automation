"""Synthesize voiceover audio locally using Kokoro-82M.

Usage (inside audio/ folder):
    python <repo>/tools/audio/kokoro_tts.py --voice am_liam --speed 1.08 --file ../vo.txt --out voice.mp3
"""

import argparse
import os
import subprocess
import sys
import tempfile

# Point phonemizer/misaki to Homebrew espeak-ng on macOS to avoid espeakng-loader path bugs.
if sys.platform == "darwin":
    hb_data = "/opt/homebrew/share/espeak-ng-data"
    hb_lib = "/opt/homebrew/lib/libespeak-ng.dylib"
    if os.path.isdir(hb_data) and "ESPEAK_DATA_PATH" not in os.environ:
        os.environ["ESPEAK_DATA_PATH"] = hb_data
    if os.path.isfile(hb_lib) and "PHONEMIZER_ESPEAK_LIBRARY" not in os.environ:
        os.environ["PHONEMIZER_ESPEAK_LIBRARY"] = hb_lib

import numpy as np
import soundfile as sf
from kokoro import KPipeline

SAMPLE_RATE = 24000


def synthesize(text: str, voice: str, speed: float, lang: str, out_path: str) -> None:
    """Synthesize text with Kokoro-82M and write to .mp3 or .wav."""
    pipeline = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
    chunks = [audio for _, _, audio in pipeline(text, voice=voice, speed=speed)]
    if not chunks:
        raise RuntimeError("Kokoro produced no audio chunks.")
    full_audio = np.concatenate(chunks)
    duration = len(full_audio) / SAMPLE_RATE

    if out_path.lower().endswith(".wav"):
        sf.write(out_path, full_audio, SAMPLE_RATE)
    else:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_wav = tmp.name
        try:
            sf.write(tmp_wav, full_audio, SAMPLE_RATE)
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", tmp_wav, "-b:a", "192k", out_path],
                check=True,
            )
        finally:
            if os.path.exists(tmp_wav):
                os.remove(tmp_wav)

    print(f"Synthesized {duration:.2f}s ({voice}, speed={speed}) -> {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Local Kokoro-82M TTS generator")
    parser.add_argument("--voice", default="am_liam", help="Kokoro voice ID (e.g. am_liam)")
    parser.add_argument("--speed", type=float, default=1.08, help="Speech speed multiplier")
    parser.add_argument("--lang", default=None, help="Kokoro lang_code (defaults to voice prefix)")
    parser.add_argument("--file", required=True, help="Input text file (e.g. ../vo.txt)")
    parser.add_argument("--out", default="voice.mp3", help="Output audio path (.mp3 or .wav)")
    args = parser.parse_args()

    with open(args.file, encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        raise ValueError(f"Input file is empty: {args.file}")

    lang = args.lang or (args.voice[0] if args.voice and args.voice[0] in ("a", "b") else "a")
    synthesize(text=text, voice=args.voice, speed=args.speed, lang=lang, out_path=args.out)


if __name__ == "__main__":
    main()
