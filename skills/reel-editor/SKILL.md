---
name: reel-editor
license: MIT. Keep the LICENSE file and the credit to Hiro (@hrxm) in every copy.
description: Edits a raw talking-head video into a finished vertical Reel. Transcribes it, picks the best lines, removes pauses and "uhh" sounds, and adds title, captions, zooms, split-screen clips and music that ducks under the voice, with all text clear of the Instagram buttons. Use it whenever the user has a raw or selfie video and wants it edited, cut, shortened, captioned, subtitled or turned into a Reel, Short or TikTok, even if they only say "edit this video" or "remove the silences". Also use it to change the look or fix the text position of a Reel made with it. Not for AI-generated video or for long horizontal films.
---

# Reel Editor

Turn a raw selfie video into a Reel that people watch to the end. Two things matter most: the story must make sense on its own, and nothing may look or sound broken. The scripts do the technical work; your job is to choose the lines, write the plan and check the result.

By Hiro, from [Azukr](https://azukr.com) · [Instagram @hrxm](https://instagram.com/hrxm) · [GitHub](https://github.com/hrxm/reel-editor)

Talk to the user in their own language. You cannot hear the video, so say which seconds they should listen to.

## Setup

Run `uv run KIT/scripts/setup_assets.py` (`KIT` is the folder of this file). It downloads fonts and music to `~/.reel-editor` and says `ready:` when all is fine. If `uv` or `ffmpeg` is missing, read [references/setup.md](references/setup.md), show the user what you will install and wait for a yes.

## Workflow

`KIT` below means the folder of this SKILL.md. Keep the raw video untouched. Save each version under a new name (`plan_v1.json`, `reel_v1.mp4`, `plan_v2.json`...), never overwrite.

### 1. Ask and measure

- First video ever (`~/.reel-editor/settings.json` has `"asked": false`): do the questions in [references/preferences.md](references/preferences.md), then set it to `true`.
- Every video: ask in one short message where it will be posted and if the saved look is still fine. Instagram Reels is the default. For another app, read [references/safe-areas.md](references/safe-areas.md): its buttons are in other places and were not measured yet.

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

Copy `KIT/assets/plan_example.json` next to the video and fill it in. **All times are in seconds of the raw video**; the script converts them.

The example is short on purpose; the full list of fields:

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

Look settings can also go in the plan, only for that video: see [references/style-guide.md](references/style-guide.md#settings).

### 7. Test stills

`uv run KIT/scripts/edit_reel.py plan_v1.json test.jpg --stills 1 5 12 20 30 --guides`

These times are of the **final** video. `--guides` paints the area of the app's buttons in red; leave it out to see the clean image. Pick the moments with the longest title, the longest caption and each split screen. Open every image and check:

- [ ] Title does not cover the eyes; caption does not cover the mouth
- [ ] No text in the red area, including text inside clips and boards
- [ ] No NOTE in the output, no spelling mistake, accents correct
- [ ] In split screen, the whole face is visible and the subject of the clip is not cut off
- [ ] The old title is not showing during a split-screen transition

### 8. Render and check

`uv run KIT/scripts/edit_reel.py plan_v1.json reel_v1.mp4`

- [ ] Transcribe the result: no word missing, no leftover "uhh"
- [ ] Look at one frame every 2 seconds
- [ ] Give the user the exact seconds of the riskiest cuts, and ask them to listen there with headphones

## When to read the other files

| File | Read it when |
|---|---|
| [references/preferences.md](references/preferences.md) | first video, or "change my settings" |
| [references/style-guide.md](references/style-guide.md) | before writing the plan: titles, captions, zooms, clips, boards, sound |
| [references/safe-areas.md](references/safe-areas.md) | another app, text near a button, or a board or clip with text |
| [references/rights.md](references/rights.md) | before using any clip, music, font or image |
| [references/troubleshooting.md](references/troubleshooting.md) | something looks or sounds wrong |
| [references/setup.md](references/setup.md) | a tool is missing |
