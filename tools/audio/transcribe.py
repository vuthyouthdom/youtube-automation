# Word-level transcript for tighten.py: words.json = [{start,end,text,words:[{w,s,e}]}]
# usage (inside your audio folder): python <repo>/tools/transcribe.py voice.mp3 [script.txt]   (script = better spelling of names)
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
# decode with ffmpeg (installed PyAV is too new for faster-whisper's own decoder)
src = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                   capture_output=True, check=True).stdout, np.float32)
model = WhisperModel('small.en', device='cpu', compute_type='int8')
# Do not feed vo.txt opening lines as initial_prompt (Whisper may treat them as prior audio and skip 0..20s)
segs, _ = model.transcribe(src, word_timestamps=True, condition_on_previous_text=False, vad_filter=False, beam_size=5)
out = []
for s in segs:
    ws = [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3)} for w in s.words if w.word.strip()]
    if ws: out.append({'start': ws[0]['s'], 'end': ws[-1]['e'], 'text': s.text.strip(), 'words': ws})
json.dump(out, open('words.json', 'w', encoding='utf8'), indent=1)
dur = len(src) / 16000.0
print(len(out), 'segments,', sum(len(s['words']) for s in out), f'words ({dur:.1f}s audio)')
if out and out[0]['start'] > 4.0:
    print(f"  ! warning: {out[0]['start']:.1f}s leading gap (0.0s -> {out[0]['start']:.1f}s) -- Whisper may have skipped opening speech")
for a, b in zip(out, out[1:]):
    gap = b['start'] - a['end']
    if gap > 4.0:
        print(f"  ! warning: {gap:.1f}s gap ({a['end']:.1f}s -> {b['start']:.1f}s) -- Whisper may have skipped speech; check audio and re-transcribe slice if needed")
if not out:
    print("  ! warning: 0 words transcribed")
elif dur - out[-1]['end'] > 5.0:
    print(f"  ! warning: transcript ends at {out[-1]['end']:.1f}s but audio is {dur:.1f}s -- Whisper may have skipped the end")
