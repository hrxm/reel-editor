# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3"]
# ///
# Reel Editor, by Hiro from Azukr (Instagram @hrxm) - https://github.com/hrxm/reel-editor. Written by Claude.
# Finds words whose beginning or ending was cut. The transcript alone misses them: speech recognition still "hears" a word without its last syllable.
#   uv run check_words.py reel_v1_cuts.json video_words.json                     (cuts written by edit_reel.py, words by transcribe.py on the RAW video)
#   uv run check_words.py reel_v1_cuts.json video_words.json reel_v1_words.json  (also compares with a transcript of the finished Reel)
import difflib, json, re, subprocess, sys
import numpy as np
C = json.load(open(sys.argv[1])); raw = json.load(open(sys.argv[2], encoding="utf-8")); keep, SPEED = C["keep"], C["speed"]; SR = 16000
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", C["video"], "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; hop = SR // 200   # 5 ms steps
db = 20 * np.log10(np.sqrt((a[:len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-6)
floor, speech = np.percentile(db, 10), np.percentile(db, 80); voice = db > floor + .25 * (speech - floor)   # lower than the cut threshold: hears soft s, t, ch, d
def out_t(t):
    acc = 0
    for x, y in keep:
        if x <= t <= y: return (acc + t - x) / SPEED
        acc += y - x
    return None
def true_end(w):  # where the voice really stops: recognised end times are early, and the next word's start may be wrong too
    i, stop, gap = int(w["end"] * 200), int((w["end"] + .4) * 200), 0
    while i < min(stop, len(voice)) and gap < 8:   # 40 ms of silence ends it (the closure in "ch" or "t" is shorter)
        gap = 0 if voice[i] else gap + 1; i += 1
    return (i - gap) / 200
bad = []
for k, w in enumerate(raw):
    piece = next(((x, y) for x, y in keep if x < (w["start"] + w["end"]) / 2 < y), None)
    if not piece: continue   # word not used
    nxt = raw[k + 1] if k + 1 < len(raw) else None
    if nxt and piece[0] < (nxt["start"] + nxt["end"]) / 2 < piece[1] and nxt["start"] < piece[1] - .05: continue   # next word follows in the same piece: no cut here
    e = true_end(w)
    if e - piece[1] > .03:
        lost = db[int(piece[1] * 200):int(e * 200) + 1].max()
        if lost > speech - 12: bad.append((w["start"], w["word"], f"cut while the voice is still going ({int((e - piece[1]) * 1000)} ms): not a silence", out_t(piece[1])))
        elif lost > floor + .4 * (speech - floor): bad.append((w["start"], w["word"], f"soft ending cut ({int((e - piece[1]) * 1000)} ms), like a final s, t, ch or d", out_t(piece[1])))
for k, w in enumerate(raw):   # starts: recognised start times are reliable, except for very long "words" (merged repeats)
    piece = next(((x, y) for x, y in keep if x < (w["start"] + w["end"]) / 2 < y), None)
    if piece and w["end"] - w["start"] < 1.2 and piece[0] - w["start"] > .03:
        bad.append((w["start"], w["word"], f"start cut, about {int((piece[0] - w['start']) * 1000)} ms lost", out_t(piece[0])))
if len(sys.argv) > 3:   # second check: compare with the transcript of the finished Reel
    fin = json.load(open(sys.argv[3], encoding="utf-8")); norm = lambda t: re.sub(r"\W", "", t.lower())
    used = [w for w in raw if any(x < (w["start"] + w["end"]) / 2 < y for x, y in keep)]
    m = difflib.SequenceMatcher(a=[norm(w["word"]) for w in used], b=[norm(w["word"]) for w in fin], autojunk=False)
    for tag, i1, i2, j1, j2 in m.get_opcodes():
        if tag in ("delete", "replace"):
            for w in used[i1:i2]: bad.append((w["start"], w["word"], "missing or changed in the finished Reel" + (f" (heard: {' '.join(f['word'] for f in fin[j1:j2])})" if j2 > j1 else ""), out_t(w["start"])))
        if tag == "equal":
            for w, f in zip(used[i1:i2], fin[j1:j2]):
                d0, d1 = (w["end"] - w["start"]) / SPEED, f["end"] - f["start"]
                if d0 > .15 and d1 < d0 * .85: bad.append((w["start"], w["word"], f"{int(100 - 100 * d1 / d0)}% shorter in the finished Reel", f["start"]))
if not bad: print("ok: no cut word found. Still ask the user to listen to the joins with headphones."); sys.exit()
print("CHECK THESE WORDS (raw time, word, problem, time in the Reel). Listen to each one. Fix: move the segment edge to a real silence, or raise keep_s.")
print("A cut at the end of a segment that removes a retake on purpose can be fine; a syllable that is gone is not.")
for t, w, why, o in sorted(bad): print(f"  raw {t:7.2f}  {w!r:16} {why}" + (f"   -> Reel {o:.2f}s" if o is not None else ""))
sys.exit(1)
