# Style guide

These are starting values, not rules. The user's preferences come first.

Canvas: 1080 x 1920, 30 fps. Positions are measured from the top.

**Title**
- Font from the preferences (first option [Bowlby One](https://fonts.google.com/specimen/Bowlby+One)), white, capitals, 62 px, up to 3 short lines, centre at y = 395.
- If tilted, lines climb 1.7 degrees to the right while the letters stay upright. It gives energy without looking crooked.
- Change it with each part of the story, about 4 titles per video: hook quote → what it is about → question → request. The last one carries the call to action.
- Hidden during split screen, so it never covers the clip.

**Captions**
- Font from the preferences (first option [Commissioner](https://fonts.google.com/specimen/Commissioner)), bold, white, 66 px, centre at y = 1335: below the mouth and above the Instagram buttons. Up to about 22 characters stay on one line; longer ones break in two automatically, because the column of buttons on the right leaves 680 px for centred text. Short is still better.
- Break at natural pauses. Each caption starts together with its first word.
- 2 or 3 highlight words per video, no more: 150 px, in the highlight colour, slightly rotated, with a small bounce.
- Foreign words on screen: original script, then pronunciation, then translation, one line each, one colour each.

**Shadow.** Two layers: a tight one (5 px down, small blur) for the edge, and a wide one (9 px down, large blur) for light backgrounds. It replaces the outline, which looks cheap.

**Zoom**
- Change at every new topic. Alternate between wide (1.00 to 1.05) and close (1.12 to 1.18), always drifting in slowly. The change also hides the cuts.
- The opening has a quick punch-in of 0.4 s.

**Split screen and B-roll**
- Clip on the top half, speaker on the bottom half, thin white line between them. The caption moves to just below the line. Text inside a clip must also respect the safe area.
- Only when a word asks for an image. 2 to 5 seconds each, 2 or 3 per video.
- If no good clip exists, a highlight word is better than a bad clip.
- For text, lists or a school theme, make your own board: copy `KIT/assets/board_example.json`, edit it, and run `uv run KIT/scripts/chalkboard.py board.json board.mp4`. For Japanese use `fonts/YuseiMagic-Regular.ttf`.

**Colour.** Original by default, because every room has its own light. If the video is dark, show the user the same still with `brightness` 0, 10 and 20 and let them pick. If they have a hand-edited version they like, measure it and copy it with `color_curve`.

**Sound**
- Voice: low rumble removed, noise reduction only in a noisy room (`"voice": {"denoise": "auto"}`, or `true`/`false`), gentle compression, final level -14 LUFS.
- Music: 26 dB below the voice during speech and 19 dB below in the pauses. Fades out at the end; a short track loops.
- A soft whoosh when a clip enters and a small pop on highlight words.

## Settings

Anything from `settings.json` can also go in the plan, only for that video: `fonts`, `speed`, `brightness`, `music` (`file`, `start`, `speech_db`, `pause_db`, `fade_out_s`, or `false` for none), `voice` (`denoise`), `pauses` (`threshold_db`, `min_s`, `keep_s`), `title_size` 62, `title_y` 395, `title_tilt` 1.7, `title_line_gap` 0.98, `caption_size` 66, `caption_y` 1335, `safe_area`, `caption_weight` 740, `highlight_size` 150, `highlight_color` [255, 221, 51], `opening_punch` true, `sound_effects` true. For full control of the colour, `color_curve` takes input and output levels: `{"in": [0, 128, 255], "r": [...], "g": [...], "b": [...]}`.
