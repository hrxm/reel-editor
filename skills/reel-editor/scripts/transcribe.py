# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "faster-whisper>=1.1"]
# ///
# Reel Editor, by Hiro from Azukr (Instagram @hrxm) - https://github.com/hrxm/reel-editor
# Word-by-word transcript, plus the places where an "uhh" or a dragged vowel may be hiding.
#   uv run transcribe.py video.mov pt      (language code: en, pt, ja, es...; leave it out to detect)
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
v = sys.argv[1]; lang = sys.argv[2] if len(sys.argv) > 2 else None; SR = 16000
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8").transcribe(a, language=lang, word_timestamps=True, condition_on_previous_text=False)
words = []
for s in segs:
    print(f"\n[{s.start:.2f} - {s.end:.2f}]"); ws = [(round(float(w.start), 2), round(float(w.end), 2), w.word.strip()) for w in s.words]
    print(" ".join(f"{b:.2f}:{t}" for b, _, t in ws)); words += ws
json.dump([{"start": b, "end": e, "word": t} for b, e, t in words], open(os.path.splitext(v)[0] + "_words.json", "w", encoding="utf-8"), ensure_ascii=False)
hop = SR // 100; db = 20 * np.log10(np.sqrt((a[:len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-6)
floor, speech = np.percentile(db, 10), np.percentile(db, 80); loud = db > floor + .4 * (speech - floor)
print("\nCHECK THESE GAPS (longer than the word needs). 'sound' = islands of voice inside the gap:")
for (b, _, t), (c, _, u) in zip(words, words[1:]):
    if c - b - (.12 + .06 * len(t)) < .45: continue
    isl, k, end = [], int(b * 100), int(c * 100)
    while k < end:
        if loud[k]:
            j = k
            while j < end and loud[j]: j += 1
            if j - k >= 6: isl.append(f"{k / 100:.2f}-{j / 100:.2f}")
            k = j
        else: k += 1
    print(f"  {b:.2f} '{t}' -> {c:.2f} '{u}'  sound: {', '.join(isl) or 'none (plain pause)'}")
