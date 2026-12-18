---
name: reel-editor
license: MIT. Keep the LICENSE file and the credit to Hiro (@hrxm) in every copy.
description: Edits a raw talking-head video into a finished vertical Reel. Transcribes it, picks the best lines, removes pauses and "uhh" sounds, and adds title, captions, zooms, split-screen clips and music that ducks under the voice, with all text clear of the Instagram buttons. Use it whenever the user has a raw or selfie video and wants it edited, cut, shortened, captioned, subtitled or turned into a Reel, Short or TikTok, even if they only say "edit this video" or "remove the silences". Also use it to change the look or fix the text position of a Reel made with it. Not for AI-generated video or for long horizontal films.
---

# Reel Editor

Turn a raw selfie video into a Reel that people watch to the end. Two things matter most: the story must make sense on its own, and nothing may look or sound broken. A cut syllable is the worst mistake: a slightly longer pause is fine, an eaten word is not. The scripts do the technical work; your job is to choose the lines, write the plan and check the result.

By Hiro, from [Azukr](https://azukr.com) · [Instagram @hrxm](https://instagram.com/hrxm) · [GitHub](https://github.com/hrxm/reel-editor)

Talk to the user in their own language. You cannot hear the video, so say which seconds they should listen to.

## Setup

Run `uv run KIT/scripts/setup_assets.py` (`KIT` is the folder of this file). It downloads fonts and music to `~/.reel-editor` and says `ready:` when all is fine. If `uv` or `ffmpeg` is missing, read [references/setup.md](references/setup.md), show the user what you will install and wait for a yes.

## Workflow

`KIT` below means the folder of this SKILL.md. Keep the raw video untouched. Save each version under a new name (`plan_v1.json`, `reel_v1.mp4`, `plan_v2.json`...), never overwrite.

### 1. Ask and measure

- If `~/.reel-editor/style.md` exists, or the user gives you a style file, read it first. It is their own approved style: follow it, and do not ask again what it already answers. Save a file they give you there, so the next video finds it.
- First video ever (`~/.reel-editor/settings.json` has `"asked": false`): do the questions in [references/preferences.md](references/preferences.md), then set it to `true`.
- Every video: ask in one short message where it will be posted and if the saved look is still fine. Instagram Reels is the default. For another app, read [references/safe-areas.md](references/safe-areas.md): its buttons are in other places and were not measured yet.

`uv run KIT/scripts/check_video.py VIDEO`

It gives the face position, the pause threshold and, when the face is low, a caption position above the head. If it warns about HDR or a horizontal video, tell the user before going on.

If the user has a version they edited by hand, study it first and copy its style: compare length and speed, colour, title and caption position, font, shadow.

### 2. Transcribe

`uv run KIT/scripts/transcribe.py VIDEO en`

- Prints each word with its time, and a list of suspicious gaps.
- Speech recognition gets names, slang and foreign words wrong. Never paste it straight into the captions: fix it from the context, and ask the user when unsure.
- It also drops a sentence that was said twice (a second take). For each long gap in the list, cut that piece out with ffmpeg and transcribe it alone: that is where repeated takes hide.
- Its word end times are early, often by 0.1 to 0.3 s. Never use them as a cut point.

### 3. Choose the lines

Target order: **hook → why I am talking about this → context in one sentence → turn or joke → request.**

- Cut: the same idea said twice, the second example of the same list, loose "so, anyway".
- Segments may be used out of order if the story gets better.
- The story decides the length. Do not cut something important to reach a round number.
- Cut only at a silence you measured, never in the middle of a word. A segment `to` goes at least 0.15 s after the recognised end of its last word, where the volume really drops; a `from` goes before the first sound of the word. When unsure, leave more.

**The first 3 seconds decide if people stay.** Put most of your effort there, in words and in picture.

**Hook.** Write about ten options and compare: does it stop the scroll, is it specific, does the video deliver it, can it be read in 3 seconds? A quote that the viewer will agree or disagree with works well as the title. It must work without sound. Show the user the best 3 or 4 as stills and let them choose.

**Pictures, together with the script.** Viewers need to see what is said. For each concept (a person, a place, an event, a number), plan a clip, an image or a written card at that moment. Make one list (time, what, suggested source, file name) and ask the user for all their own photos in one message, right after the script is approved. Photos of real people come from the user, not from you.

**Foreign words.** When the speaker says a word in another language (or a name in another script), it also appears written on screen at that moment, with its meaning. Before the render, check every such word in the transcript against the plan.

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
| `min_s` | 0.24 (0.35 when the threshold is above -55) | shorter pauses stay, so speech still breathes |
| `keep_s` | 0.085 (0.13 when the threshold is above -55) | air left on each side of the cut; a high threshold needs more, or soft endings (s, t, ch, d) get cut |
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

To place something at the right moment of the finished Reel (a board line, a card), get the final time of a raw time: `uv run KIT/scripts/edit_reel.py plan_v1.json - --times 12.5 40.1`

Look settings can also go in the plan, only for that video: see [references/style-guide.md](references/style-guide.md#settings).

### 7. Test stills

`uv run KIT/scripts/edit_reel.py plan_v1.json test.jpg --stills 1 5 12 20 30 --guides`

These times are of the **final** video. `--guides` paints the area of the app's buttons in red; leave it out to see the clean image. Pick the moments with the longest title, the longest caption and each split screen. Open every image and check:

- [ ] Title does not cover the eyes; caption does not cover the mouth
- [ ] No text in the red area, including text inside clips and boards
- [ ] No NOTE in the output, no spelling mistake, accents correct
- [ ] In split screen, the whole face is visible and the subject of the clip is not cut off
- [ ] The old title is not showing during a split-screen transition

Then render only the opening, `uv run KIT/scripts/edit_reel.py plan_v1.json opening_v1.mp4 --until 3`, and get the user's yes on it before the full render. It is cheap and it is the part that matters most.

### 8. Render and check

`uv run KIT/scripts/edit_reel.py plan_v1.json reel_v1.mp4`

It also writes `reel_v1.srt` (captions from the plan) and `reel_v1_cuts.json`.

- [ ] Find cut words: `uv run KIT/scripts/check_words.py reel_v1_cuts.json VIDEO_words.json`. Fix every word it lists before you show the video: move the segment edge to the silence, or raise `pauses.keep_s`.
- [ ] Transcribe the result (`transcribe.py reel_v1.mp4`) and run `check_words.py` again with `reel_v1_words.json` as the third file: it lists missing words and words that got shorter. No leftover "uhh" either.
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
