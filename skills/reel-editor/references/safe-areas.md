# Safe areas

Apps draw their own buttons on top of the video. Text under them cannot be read, so it must stay inside the safe area. Canvas 1080 x 1920, measured from the top left.

## Instagram Reels (default)

| Side | What the app puts there | Text limit |
|---|---|---|
| Top | "Reels / Friends" down to 210; in the feed, account name and audio down to 164 | starts at **250** |
| Left and right | some phones crop about 48 on each side in full screen | from **90** to **990** |
| Right, below 1060 | like, comment, repost and share, from 921 | up to **880** |
| Bottom | repost bubbles, profile and description, from 1462 | ends at **1420** |

Measured on one iPhone in December 2026, in full screen and in the feed, with about 40 px of slack. Other phones vary a little and the app changes, so measure again if something looks off.

`edit_reel.py` applies this by itself to titles and captions: it breaks long captions in two, shrinks what is too wide and moves what is too high or too low. It cannot see text that is **inside** a clip. In the top half of a split screen, text must stay between 250 and 870.

## TikTok, YouTube Shorts and others

Not measured yet. Say so to the user and offer two options:

1. Use the Instagram numbers for now. They are a reasonable start, not a guarantee.
2. Measure: ask for a screenshot of any video of theirs open in that app, in full screen.

## How to measure from a screenshot

1. Find two points that exist in the screenshot and in the original video, far from each other, such as the split-screen line and the corner of a title.
2. `scale` = distance in the screenshot / distance in the video. `offset` = position in the screenshot - position in the video x scale. Do it for x and y: full screen often crops the sides.
3. For the edge of each button: position in the video = (position in the screenshot - offset) / scale.
4. Add 40 px of slack, and show the user a still with `--guides` before making it the rule.
5. Save it in `~/.reel-editor/settings.json`, or in the plan for one video only:

```json
"safe_area": {"top": 250, "left": 90, "right": 990, "buttons_from": 1060, "buttons_left": 880, "bottom": 1420}
```
