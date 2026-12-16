---
name: reel-editor
description: Edits a raw talking-head video into a vertical Reel - transcribes, picks the best lines, removes pauses and filler sounds, adds title, captions, zooms, split-screen B-roll and ducked music. Use when the user gives a raw vertical video and asks to edit it, cut it, caption it or make a Reel, Short or TikTok.
---

# Reel Editor for Claude Code

Give Claude a raw selfie video, get back a finished Reel: cut, captioned, zoomed, with B-roll and music.

**By Hiro, from [Azukr](https://azukr.com)** · [Instagram @hrxm](https://instagram.com/hrxm) · [GitHub](https://github.com/hrxm/reel-editor)

## Quick start (for you, the human)

You only need Claude Code installed. Everything else is set up for you.

1. Make a folder, for example `reels`, and put this file and your raw video inside.
2. Open Claude Code in that folder.
3. Paste this:

   > Read REEL_EDITOR.md and run the Setup section. Tell me what you are going to install before you install it.

4. Close and reopen Claude Code. Then paste this, with your file name and language:

   > /reel-editor Edit my_video.mov. I speak English. Show me the script you chose and some test stills before the full render.

5. Watch the result **with headphones**. Claude cannot hear the video. It only checks by transcript and by measuring the sound.

What to expect: about 2 GB of downloads the first time, mostly the speech model. No paid tools besides your Claude plan. Your video is processed on your computer, but the transcript and the test stills are sent to Claude.

**Filming tips:** vertical, 1080p or 4K, HDR off, light on your face, some free space above your head for the title. Pause between ideas: pauses are easy to cut, words glued together are not.

```mermaid
flowchart LR
  A[Raw video] --> B[Measure] --> C[Transcribe] --> D[Choose lines] --> E[Story test] --> F[Write plan] --> G[Test stills] --> H[Render] --> I[Check]
  I -->|fix| F
```

---

# Instructions for Claude

Everything from here on is for Claude Code. Talk to the user in their own language.

## Setup

Run once. Show the list to the user and wait for a yes before installing.

**1. Tools**

| Tool | Why | macOS | Windows | Linux |
|---|---|---|---|---|
| [FFmpeg](https://ffmpeg.org/download.html) | reads and writes video | `brew install ffmpeg` | `winget install --id=Gyan.FFmpeg -e` | `sudo apt install ffmpeg` |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | installs Python and the libraries by itself | `brew install uv` | `winget install --id=astral-sh.uv -e` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

On a Mac without [Homebrew](https://brew.sh), ask the user to install it first: it asks for their password, so they must run it in their own Terminal. After installing, open a new shell and check `ffmpeg -version` and `uv --version`.

**2. Unpack the kit.** The scripts are at the end of this file. Do not retype them: save the snippet below as `unpack.py` next to this file and run `uv run --no-project --python 3.12 unpack.py REEL_EDITOR.md`. It creates the skill in `~/.claude/skills/reel-editor/` and downloads the fonts and one music track.

```python
import pathlib, re, subprocess, sys
md = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"); kit = pathlib.Path.home() / ".claude/skills/reel-editor"
for name, body in re.findall(r"<!-- file: (\S+) -->\n````\w*\n(.*?)\n````", md, re.S):
    f = kit / name; f.parent.mkdir(parents=True, exist_ok=True)
    if name == "settings.json" and f.exists(): continue   # never overwrite the user's choices
    f.write_text(body + "\n", encoding="utf-8"); print("wrote", f)
(kit / "SKILL.md").write_text(md.split("\n<!-- KIT FILES -->\n")[0], encoding="utf-8")
G = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
for name, url in {"fonts/BowlbyOne-Regular.ttf": G + "bowlbyone/BowlbyOne-Regular.ttf", "fonts/Commissioner.ttf": G + "commissioner/Commissioner%5BFLAR,VOLM,slnt,wght%5D.ttf",
                  "fonts/Anton-Regular.ttf": G + "anton/Anton-Regular.ttf", "fonts/ArchivoBlack-Regular.ttf": G + "archivoblack/ArchivoBlack-Regular.ttf",
                  "fonts/Montserrat.ttf": G + "montserrat/Montserrat%5Bwght%5D.ttf", "fonts/Figtree.ttf": G + "figtree/Figtree%5Bwght%5D.ttf", "fonts/NotoSansJP.ttf": G + "notosansjp/NotoSansJP%5Bwght%5D.ttf",
                  "fonts/PatrickHand-Regular.ttf": G + "patrickhand/PatrickHand-Regular.ttf", "fonts/YuseiMagic-Regular.ttf": G + "yuseimagic/YuseiMagic-Regular.ttf",
                  "music/funshine_cc0.mp3": "https://archive.org/download/freepd/upbeat/Funshine.mp3"}.items():
    f = kit / name; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): continue
    ok = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-all-errors", "-o", str(f), url]).returncode == 0
    if not ok: f.unlink(missing_ok=True)   # no half files
    print("downloaded" if ok else "FAILED, run this script again:", f, "" if ok else url)
```

**3. Check.** Run `uv run ~/.claude/skills/reel-editor/scripts/check_video.py VIDEO` on the user's video. If it prints the size and the loudness, the setup works. Tell the user to restart Claude Code so `/reel-editor` appears.

**4. Optional writing skills.** They help with hooks and scripts; the editor works without them. They are made by other people (MIT licence), so tell the user and read each `SKILL.md` before installing. Copy only the folders you need into `~/.claude/skills/`.

| Skill | What we use it for | Where |
|---|---|---|
| `hook-writer` | writes several hooks with different mechanisms | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `reels-script` | structure of a Reel, works-on-mute test | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `ad-hook-analyzer` | ranks the hooks | [mbfinotti/advertising-skills](https://github.com/mbfinotti/advertising-skills) |

## Preferences: ask, do not assume

The look belongs to the user. The first time they use the kit, or when they say "change my settings", ask the questions below, at most four at a time, with the first option as the suggested one. If they say "you choose", use the first options. Save the answers in `KIT/settings.json`; every video uses them, and a plan can override any of them.

| Question | Options | Setting |
|---|---|---|
| Title font? | **Bowlby One** (heavy, playful) · **Anton** (tall, narrow) · **Archivo Black** (clean) · their own file | `fonts.title`, `title_size` |
| Caption font? | **Commissioner** (soft) · **Montserrat** (wide, modern) · **Figtree** (simple) · **Noto Sans JP** (needed for Japanese) · their own file | `fonts.caption` |
| Title straight or tilted? | slightly tilted: 1.7 · straight: 0 | `title_tilt` |
| Highlight colour? | yellow · white · their brand colour | `highlight_color` |
| Brightness? | original: 0 · a little: 10 · clearly brighter: 20 | `brightness` |
| Pace? | natural: 1.1 · lively: 1.2 · fast: 1.3 | `speed` |
| Music? | the kit's track · their own file · none | `music` |
| Sound effects and opening punch? | yes · no | `sound_effects`, `opening_punch` |

For fonts, colour and brightness, words are not enough: render the same test still with each option and let them choose by looking.

| Title font | File | `title_size` |
|---|---|---|
| Bowlby One | `fonts/BowlbyOne-Regular.ttf` | 62 |
| Anton | `fonts/Anton-Regular.ttf` | 84 |
| Archivo Black | `fonts/ArchivoBlack-Regular.ttf` | 64 |

Caption files: `fonts/Commissioner.ttf`, `fonts/Montserrat.ttf`, `fonts/Figtree.ttf`, `fonts/NotoSansJP.ttf`. Bowlby One, Anton and Archivo Black have no Japanese characters: for a Japanese title use Noto Sans JP too.

## Workflow

`KIT` below means `~/.claude/skills/reel-editor`. Keep the raw video untouched. Save each version under a new name (`plan_v1.json`, `reel_v1.mp4`, `plan_v2.json`...), never overwrite.

### 1. Measure

If `KIT/settings.json` still has `"asked": false`, do the Preferences questions first and set it to `true`.

`uv run KIT/scripts/check_video.py VIDEO`

It gives the face position and the pause threshold for the plan. If it warns about HDR or a horizontal video, tell the user before going on.

If the user has a version they edited by hand, study it first and copy its style: compare length and speed, colour, title and caption position, font, shadow.

### 2. Transcribe

`uv run KIT/scripts/transcribe.py VIDEO en`

- Prints each word with its time, and a list of suspicious gaps.
- Speech recognition gets names, slang and foreign words wrong. Never paste it straight into the captions: fix it from the context, and ask the user when unsure.

### 3. Choose the lines

Target order: **hook → why I am talking about this → context in one sentence → turn or joke → request.**

- Cut: the same idea said twice, the second example of the same list, loose "so, anyway".
- Segments may be used out of order if the story gets better.
- The story decides the length. Do not cut something important to reach a round number.
- Cut where there is silence or a clear drop in volume, never in the middle of a word.

**Hook.** Write about ten options and compare: does it stop the scroll, is it specific, does the video deliver it, can it be read in 3 seconds? A quote that the viewer will agree or disagree with works well as the title. It must work without sound.

### 4. Story test

Read only the chosen lines, in order, as if you had never seen the video:

- [ ] Does it sound like one person telling one story? If a sentence does not lead to the next, a piece is missing.
- [ ] Is the promise of the hook delivered?
- [ ] Do titles and captions alone tell the story, on mute?
- [ ] Can more than half of the viewers answer the final request? Ask about a wide experience, not a narrow one.
- [ ] Who would send this to whom?

Then re-read **everything you left out**. The line that speaks directly to the target audience is easy to drop by mistake.

Show the chosen script to the user before rendering.

### 5. Remove silence, breath and "uhh"

**Pauses** are removed automatically inside each segment:

| Setting | Value | Meaning |
|---|---|---|
| `threshold_db` | about -44, from `check_video.py` | below this it counts as silence |
| `min_s` | 0.24 | shorter pauses stay, so speech still breathes |
| `keep_s` | 0.085 | air left on each side of the cut |
| `speed` | 1.2 | after removing pauses, 1.3 feels rushed |

**Filler sounds** ("uhh", "ééé") are usually missing from the transcript, so look for them:

1. In the gap list of `transcribe.py`, a gap with an island of sound in the middle is the main suspect.
2. If the gap holds only an "uhh": split the segment in two and leave the whole gap out, pauses included.
3. If a vowel is dragged ("thaaat"): end one segment early in the vowel, start the next near its end, and set `"crossfade": true` on the second one. Remove only the steady part. If the sound turns out to be a real short word ("or", "a"), leave it.
4. Transcribe the result to confirm that no word was lost.

**Last word.** Weak final syllables disappear easily. Give the last segment its own entry with `"no_trim": true`, end it 0.2 to 0.3 s after the voice stops, and keep `hold_end_s` at about 0.6.

### 6. Write the plan

Copy `KIT/plan_example.json` next to the video and fill it in. **All times are in seconds of the raw video**; the script converts them.

| Field | What it does |
|---|---|
| `video` | raw file, relative to the plan |
| `segments` | lines that stay, in the order they appear: `from`, `to`, `says` (a note for humans), `no_trim`, `crossfade` |
| `titles` | `from` and `text`; `\n` breaks the line |
| `captions` | `[time, "text"]`, or `[time, "WORD", "highlight"]` for a big yellow word |
| `zooms` | `[time, start, end]` |
| `broll` | `from`, `to`, `clip`, `clip_start` (second of the clip), `center_x` (0 left, 1 right) |
| `face` | `x`, `y`: point that the zoom keeps still; `split_top`: first row shown in split screen |
| `hold_end_s` | holds the last frame |

Anything from `settings.json` can also go in the plan, only for that video: `fonts`, `speed`, `brightness`, `music` (`file`, `start`, `speech_db`, `pause_db`, `fade_out_s`, or `false` for none), `title_size` 62, `title_y` 365, `title_tilt` 1.7, `title_line_gap` 0.98, `caption_size` 66, `caption_y` 1445, `caption_weight` 740, `highlight_size` 150, `highlight_color` [255, 221, 51], `opening_punch` true, `sound_effects` true. For full control of the colour, `color_curve` takes input and output levels: `{"in": [0, 128, 255], "r": [...], "g": [...], "b": [...]}`.

### 7. Test stills

`uv run KIT/scripts/edit_reel.py plan_v1.json test.jpg --stills 1 5 12 20 30`

These times are of the **final** video. Open every image and check:

- [ ] Title does not cover the eyes; caption does not cover the mouth
- [ ] No caption warning in the output, no spelling mistake, accents correct
- [ ] In split screen, the whole face is visible and the subject of the clip is not cut off
- [ ] The old title is not showing during a split-screen transition

### 8. Render and check

`uv run KIT/scripts/edit_reel.py plan_v1.json reel_v1.mp4`

- [ ] Transcribe the result: no word missing, no leftover "uhh"
- [ ] Look at one frame every 2 seconds
- [ ] Give the user the exact seconds of the riskiest cuts, and ask them to listen there with headphones

## Style guide

These are starting values, not rules. The user's preferences come first.

Canvas: 1080 x 1920, 30 fps. Positions are measured from the top.

**Title**
- Font from the preferences (first option [Bowlby One](https://fonts.google.com/specimen/Bowlby+One)), white, capitals, 62 px, up to 3 short lines, centre at y = 365.
- If tilted, lines climb 1.7 degrees to the right while the letters stay upright. It gives energy without looking crooked.
- Change it with each part of the story, about 4 titles per video: hook quote → what it is about → question → request. The last one carries the call to action.
- Hidden during split screen, so it never covers the clip.

**Captions**
- Font from the preferences (first option [Commissioner](https://fonts.google.com/specimen/Commissioner)), bold, white, 66 px, one line, up to about 26 characters, centre at y = 1445. This keeps them above the Instagram buttons and below the mouth.
- Break at natural pauses. Each caption starts together with its first word.
- 2 or 3 highlight words per video, no more: 150 px, in the highlight colour, slightly rotated, with a small bounce.
- Foreign words on screen: original script, then pronunciation, then translation, one line each, one colour each.

**Shadow.** Two layers: a tight one (5 px down, small blur) for the edge, and a wide one (9 px down, large blur) for light backgrounds. It replaces the outline, which looks cheap.

**Zoom**
- Change at every new topic. Alternate between wide (1.00 to 1.05) and close (1.12 to 1.18), always drifting in slowly. The change also hides the cuts.
- The opening has a quick punch-in of 0.4 s.

**Split screen and B-roll**
- Clip on the top half, speaker on the bottom half, thin white line between them. The caption moves to just below the line.
- Only when a word asks for an image. 2 to 5 seconds each, 2 or 3 per video.
- If no good clip exists, a highlight word is better than a bad clip.
- For text, lists or a school theme, make your own board: copy `KIT/board_example.json`, edit it, and run `uv run KIT/scripts/chalkboard.py board.json board.mp4`. For Japanese use `fonts/YuseiMagic-Regular.ttf`.

**Colour.** Original by default, because every room has its own light. If the video is dark, show the user the same still with `brightness` 0, 10 and 20 and let them pick. If they have a hand-edited version they like, measure it and copy it with `color_curve`.

**Sound**
- Voice: low rumble removed, light noise reduction, compression, final level about -14 LUFS.
- Music: 19 dB below the voice during speech and 12 dB below in the pauses. Fades out at the end.
- A soft whoosh when a clip enters and a small pop on highlight words.

## Rights

- **Clips:** [Coverr](https://coverr.co) is free for commercial use without credit ([licence](https://coverr.co/license)). Skip the sponsored results, which belong to paid sites. Let the user choose or approve the clips.
- **Music:** only CC0 if the user does not want to give credit. The track in the kit, "Funshine" by Kevin MacLeod, has the CC0 licence written in the file's own information; its original site, FreePD, has closed. Instagram may still flag a track by mistake.
- **Fonts:** the ones in the kit are open (SIL Open Font License). Fonts seen in phone apps are often paid for commercial use: check before using them elsewhere.
- **Books, films, other people's art:** not without permission. Draw something original instead.
- **Children, students, schools, clients:** ask before showing faces or names.

## Problems

| Symptom | Fix |
|---|---|
| Last syllable is cut | `no_trim` on the last segment, and a later `to` |
| A cut clicks or sounds strange | move it to the nearest silence, or use `crossfade` inside a vowel |
| A word disappeared | lower `threshold_db` by 4, or raise `keep_s` to 0.12 |
| Story jumps | a connecting line is missing: go back to step 4 |
| Colours look washed out | HDR video: convert to SDR or record with HDR off |
| Voice sounds slightly metallic | this FFmpeg has no `rubberband` filter; set `speed` to 1.1 |
| "caption too wide" | split it in two |
| Render is slow | normal: about 1 to 3 minutes for a 1-minute Reel |
| A download fails in Setup | run `unpack.py` again: it only gets what is missing. Without the music file, set `"music": false` |
| First transcription is slow | it is downloading the speech model ([faster-whisper](https://github.com/SYSTRAN/faster-whisper)), only once |

<!-- KIT FILES -->

# Kit files

Claude: do not read or retype this part. `unpack.py` extracts it.

## scripts/check_video.py

<!-- file: scripts/check_video.py -->
````python
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.9,<5"]
# ///
# Reel Editor - Hiro, Azukr (@hrxm)
# Measures the raw video and suggests values for the plan.   uv run check_video.py video.mov
import json, re, subprocess, sys
import cv2, numpy as np
v = sys.argv[1]; W, H, SR = 1080, 1920, 16000
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v], capture_output=True, check=True).stdout)
vs = next(s for s in info["streams"] if s["codec_type"] == "video"); dur = float(info["format"]["duration"])
rot = next((abs(int(d["rotation"])) for d in vs.get("side_data_list", []) if "rotation" in d), 0)
w, h = (vs["height"], vs["width"]) if rot in (90, 270) else (vs["width"], vs["height"])
print(f"size {w}x{h}, {dur:.1f}s, {vs['avg_frame_rate']} fps")
if w > h: print("WARNING: horizontal video. The sides will be cropped to 9:16")
if vs.get("color_transfer") in ("arib-std-b67", "smpte2084"): print("WARNING: HDR video. Colours may look washed out: convert to SDR first, or record with HDR off")
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; hop = SR // 100
db = 20 * np.log10(np.sqrt((a[:len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-6)
floor, speech = np.percentile(db, 10), np.percentile(db, 80); thr = round(floor + .55 * (speech - floor))
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vn", "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
print(f"loudness {re.search(r'Input Integrated:\s*(\S+)', log).group(1)} LUFS (the edit brings it to about -14)")
print(f"room noise {floor:.0f} dB, speech {speech:.0f} dB  ->  pauses.threshold_db: {thr}")
det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); found = []
for t in np.linspace(dur * .03, dur * .95, 14):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < W * H: continue
    f = det.detectMultiScale(cv2.resize(np.frombuffer(raw, np.uint8).reshape(H, W), (W // 2, H // 2)), 1.1, 6, minSize=(120, 120))
    if len(f): found.append(max(f.tolist(), key=lambda r: r[2]))
if found:
    x, y, s = np.median(np.array(found)[:, :3], 0) * 2
    print(f"face found in {len(found)}/14 frames  ->  face: {{\"x\": {x + s / 2:.0f}, \"y\": {y + s * .3:.0f}, \"split_top\": {int(np.clip(y - s * .2, 0, 960))}}}")
else: print("face not found: look at a still and set face.x, face.y and face.split_top by hand")
````

## scripts/transcribe.py

<!-- file: scripts/transcribe.py -->
````python
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "faster-whisper>=1.1"]
# ///
# Reel Editor - Hiro, Azukr (@hrxm)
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
````

## scripts/edit_reel.py

<!-- file: scripts/edit_reel.py -->
````python
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.9,<5", "pillow>=10.1"]
# ///
# Reel Editor - Hiro, Azukr (@hrxm)
# Builds a talking-head Reel from a JSON plan. Every time in the plan refers to the RAW video.
#   uv run edit_reel.py plan.json out.mp4                     full render
#   uv run edit_reel.py plan.json test.jpg --stills 3 10 22   test images only (times of the FINAL video)
import json, os, subprocess, sys, tempfile
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1080, 1920, 30, 48000
FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"   # any input size becomes 1080x1920
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan_path, out = sys.argv[1], sys.argv[2]
shots = [float(x) for x in sys.argv[4:]] if "--stills" in sys.argv else None
P = json.load(open(plan_path, encoding="utf-8")); cfg = os.path.join(KIT, "settings.json")
if os.path.exists(cfg):  # user's saved preferences; the plan wins
    S = json.load(open(cfg, encoding="utf-8"))
    if "brightness" in P: S.pop("color_curve", None)
    P = {**S, **P, "fonts": {**S.get("fonts", {}), **P.get("fonts", {})}}
BASE = os.path.dirname(os.path.abspath(plan_path))
def path(p):  # looks next to the plan first, then inside the kit
    for c in (p, os.path.join(BASE, p), os.path.join(KIT, p)):
        if os.path.isabs(c) and os.path.exists(c): return c
    sys.exit(f"File not found: {p} (looked next to the plan and in {KIT})")
SRC, SPEED = path(P["video"]), P.get("speed", 1.2)
run = lambda a, **k: subprocess.run(a, check=True, **k)

# ---------- 1. cuts: chosen segments, minus the pauses ----------
pcm = run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
hop = SR // 100; n = len(audio) // hop
db = 20 * np.log10(np.sqrt((audio[:n * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-6)
pa = {"threshold_db": -44, "min_s": .24, "keep_s": .085, **P.get("pauses", {})}; quiet = db < pa["threshold_db"]; keep = []
for t in P["segments"]:
    a, b = t["from"], t["to"]; i, cur = int(a * 100), a
    while i < int(b * 100):
        if quiet[i]:
            j = i
            while j < int(b * 100) and quiet[j]: j += 1
            if not t.get("no_trim") and (j - i) / 100 > pa["min_s"]:
                e, s = i / 100 + pa["keep_s"], j / 100 - pa["keep_s"]
                if e - cur > .05: keep.append((cur, e))
                cur = s
            i = j
        else: i += 1
    if b - cur > .05: keep.append((cur, b))
def to_out(t):  # raw time -> final time (inside a cut: jumps to the next piece)
    acc, nxt = 0, None
    for a, b in keep:
        if a <= t <= b: return (acc + t - a) / SPEED
        if a > t and (nxt is None or a < nxt[0]): nxt = (a, acc)
        acc += b - a
    return (nxt[1] if nxt else acc) / SPEED
def to_raw(o):  # final time -> raw time
    o *= SPEED
    for a, b in keep:
        if o < b - a: return a + o
        o -= b - a
    return keep[-1][1] - 1 / FPS
HOLD = P.get("hold_end_s", 0)   # holds the last frame
DUR = sum(b - a for a, b in keep) / SPEED + HOLD; NF = int(DUR * FPS)
print(f"{len(keep)} pieces, final length {DUR:.1f}s")

# ---------- 2. text ----------
DEF = {"title": "fonts/BowlbyOne-Regular.ttf", "caption": "fonts/Commissioner.ttf"}
def font(name, size):
    f = ImageFont.truetype(path(P.get("fonts", {}).get(name, DEF[name])), size)
    try:  # variable font: uses the weight set in the plan
        f.set_variation_by_axes([min(a["maximum"], P.get("caption_weight", 740)) if b"eight" in a["name"] else a["default"] for a in f.get_variation_axes()])
    except OSError: pass
    return f
def text_img(text, f, fill, gap=1.12, rot=0, tilt=0):  # text with a soft drop shadow
    lines = text.split("\n"); asc, desc = f.getmetrics(); lh = int((asc + desc) * gap * .86)
    w = int(max(f.getlength(l) for l in lines)) + 80; h = lh * len(lines) + 80
    def draw(c):
        im = Image.new("RGBA", (w, h), (*c[:3], 0)); d = ImageDraw.Draw(im)
        for i, l in enumerate(lines): d.text(((w - f.getlength(l)) / 2, 40 + i * lh), l, font=f, fill=c)
        return im.rotate(rot, Image.BICUBIC, expand=True) if rot else im
    fg = np.array(draw((*fill, 255)))
    if tilt:  # lines climb to the right, letters stay upright
        k = np.tan(np.radians(tilt)); fg = cv2.warpAffine(fg, np.float32([[1, 0, 0], [-k, 1, k * fg.shape[1] / 2]]), fg.shape[1::-1], flags=cv2.INTER_LINEAR)
    base = fg[..., 3]; mv = lambda dy: np.roll(base, dy, 0)
    sh = np.maximum(cv2.GaussianBlur(mv(5), (0, 0), 4).astype(np.float32) * .95, cv2.GaussianBlur(mv(9), (0, 0), 13).astype(np.float32) * .9)
    sh = np.minimum(sh, 225) / 255; a = fg[..., 3].astype(np.float32) / 255; A = a + sh * (1 - a)
    rgb = fg[..., 2::-1].astype(np.float32) * a[..., None]
    return rgb, A[..., None]   # premultiplied colour (BGR), alpha
def paste(fr, img, cx, cy, scale=1.0, op=1.0):
    rgb, a = img
    if abs(scale - 1) > .004:
        s = (max(2, int(rgb.shape[1] * scale)), max(2, int(rgb.shape[0] * scale)))
        rgb, a = cv2.resize(rgb, s), cv2.resize(a, s)[..., None]
    h, w = a.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    r, a = rgb[y0 - y:y1 - y, x0 - x:x1 - x] * op, a[y0 - y:y1 - y, x0 - x:x1 - x] * op
    fr[y0:y1, x0:x1] = np.clip(fr[y0:y1, x0:x1] * (1 - a) + r, 0, 255).astype(np.uint8)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
pop = lambda x: 1 if x >= 1 else 1 + 0.35 * (1 - ease(x)) * np.cos(x * 5)   # bouncy entrance
YEL = tuple(P.get("highlight_color", [255, 221, 51])); CAP_Y, TIT_Y = P.get("caption_y", 1445), P.get("title_y", 365)
ft, fl, fd = font("title", P.get("title_size", 62)), font("caption", P.get("caption_size", 66)), font("title", P.get("highlight_size", 150))
titles = [(to_out(t["from"]), text_img(t["text"], ft, (255, 255, 255), gap=P.get("title_line_gap", .98), tilt=P.get("title_tilt", 1.7))) for t in P.get("titles", [])]
caps = []
for s, t, *k in P.get("captions", []):
    big = bool(k and k[0] == "highlight")
    caps.append([to_out(s), text_img(t, fd if big else fl, YEL if big else (255, 255, 255), rot=4 if big else 0), big])
zooms = sorted([(to_out(a), z0, z1) for a, z0, z1 in P.get("zooms", [])], key=lambda z: z[0])
titles.sort(key=lambda t: t[0]); caps.sort(key=lambda c: c[0])
for t, img, big in caps:
    if img[1].shape[1] - 80 > W - 100: print(f"WARNING: caption too wide at {t:.1f}s - split it")

# ---------- 3. B-roll ----------
def load_broll(b):
    n_ = int((b["o1"] - b["o0"]) * FPS) + 3; cx = b.get("center_x", .5)
    vf = f"fps={FPS},scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960:(iw-1080)*{cx}:(ih-960)/2,format=bgr24"
    raw = run(["ffmpeg", "-v", "error", "-ss", str(b.get("clip_start", 0)), "-i", path(b["clip"]), "-frames:v", str(n_), "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 960, 1080, 3)
brolls = []
for b in P.get("broll", []):
    b["o0"], b["o1"] = to_out(b["from"]), to_out(b["to"]); b["fr"] = load_broll(b); brolls.append(b)
TR = .2   # split-screen transition, seconds

# ---------- 4. draw each frame ----------
cc, br = P.get("color_curve"), P.get("brightness", 0)   # both empty: original colour
if not cc and br:  # lifts the midtones by br %, keeps black and white in place
    v = np.arange(256); c_ = 255 * (v / 255) ** (np.log(110 * (1 + br / 100) / 255) / np.log(110 / 255)); cc = {"in": v, "b": c_, "g": c_, "r": c_}
lut = np.stack([np.interp(np.arange(256), cc["in"], cc[c]) if cc else np.arange(256) for c in "bgr"], -1).astype(np.uint8).reshape(1, 256, 3)
face = {"x": 540, "y": 800, "split_top": 440, **P.get("face", {})}
AX, AY = face["x"], face["y"]; DY = 960 - face["split_top"]
def frame(src, o):
    z = 1.0
    for i, (t0, z0, z1) in enumerate(zooms):
        if o >= t0 - 1e-3:
            t1 = zooms[i + 1][0] if i + 1 < len(zooms) else DUR
            z = z0 + (z1 - z0) * (o - t0) / max(t1 - t0, .1)
    if P.get("opening_punch", True) and o < .4: z += .22 * (1 - ease(o / .4))
    s, cur = 0, None
    for b in brolls:
        if b["o0"] - 1e-3 <= o < b["o1"]:
            cur = b; s = min(ease((o - b["o0"]) / TR), ease((b["o1"] - o) / TR))
    z = z * (1 - s) + 1.0 * s
    ty = min(0, max(AY - AY * z, H - H * z)) ; tx = min(0, max(AX - AX * z, W - W * z))
    fr = cv2.warpAffine(cv2.LUT(src, lut), np.float32([[z, 0, tx], [0, z, ty + DY * s]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if cur is not None and s > 0:
        hb = int(960 * s); bf = cur["fr"][min(int((o - cur["o0"]) * FPS), len(cur["fr"]) - 1)]
        fr[:hb] = bf[960 - hb:]
        if hb > 6: fr[hb - 6:hb] = 255
    act = [x for x in titles if o >= x[0] - 1e-3]
    if act and s < .98: paste(fr, act[-1][1], W / 2, TIT_Y, pop((o - act[-1][0]) / .3), 1 - s)   # hidden during split screen
    act = [x for x in caps if o >= x[0] - 1e-3]
    if act:
        t0, img, big = act[-1]
        if img[1].shape[1] > 90: paste(fr, img, W / 2, CAP_Y * (1 - s) + 1022 * s, pop((o - t0) / .22) if big else 1)
    return fr

tmp = tempfile.mkdtemp(); vid = os.path.join(tmp, "v.mp4")
if shots:
    for s in shots:
        raw = run(["ffmpeg", "-v", "error", "-ss", f"{to_raw(s):.3f}", "-i", SRC, "-frames:v", "1", "-vf", f"{FIT},format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout
        cv2.imwrite(f"{out.rsplit('.', 1)[0]}_{s:05.2f}.jpg", frame(np.frombuffer(raw, np.uint8).reshape(H, W, 3), s))
    sys.exit()
def open_at(q):  # decoder starting at raw frame q
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{q / FPS:.4f}", "-i", SRC, "-vf", f"fps={FPS},{FIT},format=bgr24", "-f", "rawvideo", "-"],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 2)
dec = None
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "17",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", vid], stdin=subprocess.PIPE)
pos, src = -1, None
for i in range(NF):
    o = i / FPS; want = int(round(to_raw(o) * FPS))
    if dec is None or want < pos or want > pos + 90:   # big jump or going back in time: reopen
        if dec: dec.kill()
        dec, pos = open_at(want), want - 1
    while pos < want:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        src = buf; pos += 1
    enc.stdin.write(frame(np.frombuffer(src, np.uint8).reshape(H, W, 3), o).tobytes())
enc.stdin.close(); enc.wait(); dec.kill()

# ---------- 5. audio: join, speed up without changing pitch, clean, level ----------
fade = int(.008 * SR); parts = []
xfades = {t["from"] for t in P["segments"] if t.get("crossfade")}; prev_end = None   # crossfade: blends the waves when the cut is inside a vowel
for k_, (a, b) in enumerate(keep):
    p = audio[int(a * SR):int(b * SR)].copy(); joined = k_ + 1 < len(keep) and keep[k_ + 1][0] in xfades; r = np.linspace(0, 1, fade)
    if a in xfades:
        c = min(int(.03 * SR), len(p)); q = audio[int(prev_end * SR):int(prev_end * SR) + c]; u = np.linspace(0, 1, c); p[:c] = p[:c] * u + q * (1 - u)
    else: p[:fade] *= r
    if not joined: tail = int(.02 * SR); p[-tail:] *= np.linspace(1, 0, tail)
    prev_end = b; parts.append(p)
voice = os.path.join(tmp, "voice.raw"); np.concatenate(parts).astype(np.float32).tofile(voice)
filters = run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
tempo = f"rubberband=tempo={SPEED}" if " rubberband " in filters else f"atempo={SPEED}"
voice2 = os.path.join(tmp, "voice.f32")
run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", voice, "-af", f"highpass=f=75,afftdn=nr=8:nf=-50,{tempo},acompressor=threshold=-28dB:ratio=3:attack=8:release=120:makeup=4", "-ar", str(SR), "-f", "f32le", voice2])
mix = np.fromfile(voice2, np.float32).copy(); q = int(.1 * SR); mix[-q:] *= np.linspace(1, 0, q); mix = np.pad(mix, (0, int((HOLD + .1) * SR))).astype(np.float32); rng = np.random.default_rng(1)
def add(t, s, g):
    i = int(t * SR); e = min(i + len(s), len(mix)); mix[i:e] += s[:e - i] * g
if P.get("sound_effects", True):
    ref = np.sqrt((mix ** 2).mean()); x = np.arange(int(.25 * SR)) / SR
    ws = np.convolve(rng.standard_normal(len(x)), np.ones(14) / 14, "same") * np.sin(np.pi * x / .25) ** 2; ws /= np.abs(ws).max()
    pp = np.sin(2 * np.pi * (520 * x + 300 * x ** 2)) * np.exp(-x * 38)
    for b in brolls: add(max(b["o0"] - .08, 0), ws, ref * 1.5)
    for t, _, big in caps:
        if big: add(t, pp, ref * 1.1)
mu = P.get("music")
if mu:  # background music: ducks by itself while there is speech
    m_ = run(["ffmpeg", "-v", "error", "-ss", str(mu.get("start", 0)), "-t", str(len(mix) / SR), "-i", path(mu["file"]), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    m_ = np.frombuffer(m_, np.float32)[:len(mix)].copy(); m_ = np.pad(m_, (0, len(mix) - len(m_)))
    voice_rms = np.sqrt((mix ** 2).mean()); m_ *= voice_rms / (np.sqrt((m_ ** 2).mean()) + 1e-9)
    h_ = SR // 50; nb = len(mix) // h_ + 1; env = np.array([np.sqrt((mix[i * h_:(i + 1) * h_] ** 2).mean()) if i * h_ < len(mix) else 0 for i in range(nb)])
    speech = np.array([env[max(0, i - 8):i + 18].max() > voice_rms * .25 for i in range(nb)]).astype(float)   # holds between words
    speech = np.convolve(np.pad(speech, 12, "edge"), np.ones(25) / 25, "valid")
    g_db = np.interp(np.arange(len(mix)) / h_, np.arange(nb), mu.get("pause_db", -12) + (mu.get("speech_db", -19) - mu.get("pause_db", -12)) * speech)
    m_ *= 10 ** (g_db / 20); fi, fo = int(.08 * SR), int(mu.get("fade_out_s", .8) * SR); m_[:fi] *= np.linspace(0, 1, fi); m_[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    mix = (mix + m_).astype(np.float32)
mix.tofile(voice2)
ln = "loudnorm=I=-14:TP=-1.5:LRA=7"; inp = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", voice2]
log = run(["ffmpeg", "-hide_banner", *inp, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
ln += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
run(["ffmpeg", "-v", "error", "-y", "-i", vid, *inp, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln, "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
     "-map_metadata", "-1", "-shortest", "-movflags", "+faststart", out])
print("done:", out)
````

## scripts/chalkboard.py

<!-- file: scripts/chalkboard.py -->
````python
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.9,<5", "pillow>=10.1"]
# ///
# Reel Editor - Hiro, Azukr (@hrxm)
# Original chalkboard clip for the top half of the split screen. Text is written from left to right.
#   uv run chalkboard.py board.json board.mp4
# board.json: {"seconds": 7, "lines": [{"text": "...", "font": "fonts/PatrickHand-Regular.ttf", "size": 84, "y": 180, "color": [255,255,255], "start": 0.1, "write_s": 0.9}]}
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 1080, 960; rng = np.random.default_rng(3)
B = json.load(open(sys.argv[1], encoding="utf-8")); noise = lambda: rng.standard_normal((H, W)).astype(np.float32)
n = cv2.GaussianBlur(noise(), (0, 0), 40); s = cv2.GaussianBlur(noise(), (61, 1), 0)
fr = np.clip(np.array([62, 82, 38], np.float32) + (n / abs(n).max() * 12 + s / abs(s).max() * 7)[..., None], 0, 255).astype(np.uint8)
cv2.rectangle(fr, (0, 0), (W, 34), (62, 98, 140), -1); cv2.rectangle(fr, (0, H - 54), (W, H), (70, 108, 152), -1); cv2.rectangle(fr, (0, H - 54), (W, H - 48), (40, 66, 98), -1)
for x, c in ((120, (245, 245, 245)), (215, (150, 225, 250)), (310, (190, 180, 250))): cv2.rectangle(fr, (x, H - 74), (x + 72, H - 56), c, -1)
chalk = np.clip(.62 + cv2.resize(rng.random((H // 2, W // 2)).astype(np.float32), (W, H)) * .6, 0, 1); L = []
for l in B["lines"]:
    p = l["font"] if os.path.exists(l["font"]) else os.path.join(KIT, l["font"]); f = ImageFont.truetype(p, l["size"]); w = f.getlength(l["text"])
    if w > W - 80: print("WARNING: line too wide:", l["text"])
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).text(((W - w) / 2, l["y"] - l["size"] / 2), l["text"], font=f, fill=255)
    L.append((np.array(m).astype(np.float32) / 255 * chalk, (W - w) / 2, w, np.array(l.get("color", [255, 255, 255])[::-1], np.float32), l["start"], l["write_s"]))
e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
for i in range(int(B.get("seconds", 7) * 30)):
    o = fr.astype(np.float32)
    for m, x0, w, c, t0, d in L:
        k = (i / 30 - t0) / d
        if k > 0: q = (m * np.clip((x0 + w * min(k, 1.02) - np.arange(W)) / 14, 0, 1))[..., None]; o = o * (1 - q) + c * q
    e.stdin.write(o.astype(np.uint8).tobytes())
e.stdin.close(); e.wait(); print("done:", sys.argv[2])
````

## settings.json

<!-- file: settings.json -->
````json
{
 "asked": false,
 "fonts": {"title": "fonts/BowlbyOne-Regular.ttf", "caption": "fonts/Commissioner.ttf"},
 "title_size": 62,
 "title_tilt": 1.7,
 "highlight_color": [255, 221, 51],
 "brightness": 0,
 "speed": 1.2,
 "music": {"file": "music/funshine_cc0.mp3", "start": 0, "speech_db": -19, "pause_db": -12, "fade_out_s": 0.8},
 "sound_effects": true,
 "opening_punch": true
}
````

## plan_example.json

<!-- file: plan_example.json -->
````json
{
 "video": "my_video.mov",
 "pauses": {"threshold_db": -44, "min_s": 0.24, "keep_s": 0.085},
 "hold_end_s": 0.6,
 "segments": [
  {"from": 0.4, "to": 9.2, "says": "Quick question: if you are from Italy, you can cook, right?"},
  {"from": 14.1, "to": 18.6, "says": "I get this one aaall the"},
  {"from": 18.9, "to": 27.3, "crossfade": true, "says": "all the time, and my kitchen is a disaster"},
  {"from": 41.0, "to": 49.5, "says": "So tell me yours in the comments"},
  {"from": 49.8, "to": 51.2, "no_trim": true, "says": "Thank you!"}
 ],
 "titles": [
  {"from": 0.4, "text": "“YOU ARE ITALIAN?\nTHEN COOK FOR US!”"},
  {"from": 41.0, "text": "TELL ME YOURS\nIN THE COMMENTS"}
 ],
 "captions": [
  [0.4, "Quick question:"],
  [1.6, "if you are from Italy,"],
  [3.4, "you can"],
  [4.0, "COOK", "highlight"]
 ],
 "zooms": [[0.4, 1.0, 1.04], [14.1, 1.12, 1.16], [41.0, 1.0, 1.05]],
 "broll": [
  {"from": 18.9, "to": 23.0, "clip": "broll/kitchen.mp4", "clip_start": 2.0, "center_x": 0.5}
 ],
 "face": {"x": 540, "y": 800, "split_top": 440}
}
````

## board_example.json

<!-- file: board_example.json -->
````json
{
 "seconds": 7,
 "lines": [
  {"text": "Italian = chef?", "font": "fonts/PatrickHand-Regular.ttf", "size": 110, "y": 260, "color": [255, 255, 255], "start": 0.1, "write_s": 0.9},
  {"text": "イタリア人 ＝ シェフ？", "font": "fonts/YuseiMagic-Regular.ttf", "size": 80, "y": 480, "color": [178, 226, 250], "start": 1.0, "write_s": 0.9},
  {"text": "itariajin = shefu?", "font": "fonts/PatrickHand-Regular.ttf", "size": 66, "y": 620, "color": [250, 225, 150], "start": 1.8, "write_s": 0.7}
 ]
}
````
