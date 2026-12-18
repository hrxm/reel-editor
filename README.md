> [!IMPORTANT]
> ## ⭐ Press Star at the top of this page
> **New to GitHub?** A star is like a "like" that also saves this page in your list. It shows people the project is useful, helps them find it, and helps me a lot. You only need a free GitHub account.
>
> **📲 Made a Reel with it? Show me!** Tag [@hrxm](https://instagram.com/hrxm) on Instagram. I would love to see how you use it.

![Reel Editor for Claude Code: raw video in, Reel out](cover.png)

# Reel Editor for Claude Code

[![Downloads](https://img.shields.io/github/downloads/hrxm/reel-editor/total?label=downloads&color=10312b)](https://github.com/hrxm/reel-editor/releases/latest) [![Stars](https://img.shields.io/github/stars/hrxm/reel-editor?color=ffdd33)](https://github.com/hrxm/reel-editor/stargazers) [![License: MIT](https://img.shields.io/badge/license-MIT-10312b)](LICENSE)

Record yourself talking. Claude turns it into a finished vertical Reel, on your own computer.

| You give | You get |
|---|---|
| One raw selfie video, with pauses, "uhh" and repeated ideas | The best lines in a clear order, with no dead air |
| | Title, captions, zooms and split-screen clips |
| | Text placed clear of the Instagram buttons |
| | Clean voice, with music that gets quieter when you speak |
| | A check that no word or syllable was cut, and a captions file (.srt) |

The look is yours: on the first run Claude asks about fonts, colours, brightness, pace and music, shows you examples, and remembers your answers.

## Start

You need [Claude Code](https://code.claude.com/docs/en/overview). It installs everything else for you, and asks first.

**1.** Make a folder, put your raw video inside, and open Claude Code there.

**2.** Copy this and paste it in Claude Code:

```text
Install the reel-editor skill from https://github.com/hrxm/reel-editor
Download https://raw.githubusercontent.com/hrxm/reel-editor/main/REEL_EDITOR.md with curl, read it and follow it.
Show me what you are going to install before you install it.
```

**3.** Close and reopen Claude Code. Then paste this, with your file name and language:

```text
/reel-editor Edit my_video.mov. I speak English.
Show me the script you chose and some test stills before the full render.
```

**4.** Watch the result with headphones. Claude cannot hear it, so your ears do the last check.

The first run downloads about 2 GB. After that, there is nothing to pay for besides your Claude plan.

### Other ways to install

- **By hand:** download [reel-editor.zip](https://github.com/hrxm/reel-editor/releases/latest/download/reel-editor.zip), unpack it in `~/.claude/skills`, open Claude Code and ask it to run the setup of the reel-editor skill.
- **With the [skills](https://www.skills.sh) tool:** `npx skills add hrxm/reel-editor`

## How it works

```mermaid
flowchart LR
  A[Raw video] --> B[Transcribe] --> C[Choose the best lines] --> D[Story test] --> E[Test stills] --> F[Render] --> G[Check]
  G -->|fix| C
```

The skill is in [skills/reel-editor](skills/reel-editor): the [workflow](skills/reel-editor/SKILL.md), the [style guide](skills/reel-editor/references/style-guide.md), the [safe areas](skills/reel-editor/references/safe-areas.md) and the scripts.

## Good to know

- **Works on** macOS, Windows and Linux. The full test was done on Linux, so if something fails on your system, paste the error into Claude Code.
- **Privacy:** the video stays on your computer. The transcript and the test stills are sent to Claude.
- **Changing the look:** say "change my settings" at any time, or ask for something different in just one video.
- **Text position** is measured for Instagram Reels. TikTok and YouTube Shorts are not measured yet; Claude asks where you post.
- **Music:** the kit comes with one example track, "Funshine" by Kevin MacLeod, free to use (CC0). It is only the default. Use your own file, ask Claude to find another free track, or have no music, for every Reel or just one.
- **Fonts** in the kit are free to use too. The details are in [Rights](skills/reel-editor/references/rights.md).

## License

Free to use, change and share, at work too, under the [MIT License](LICENSE). Please keep the credit: **Reel Editor by Hiro ([@hrxm](https://instagram.com/hrxm))**. The Reels you make are yours.

The fonts, the music and the tools it installs have their own licenses.

## Thanks to

[FFmpeg](https://ffmpeg.org), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), [OpenCV](https://opencv.org), [Google Fonts](https://fonts.google.com) and the authors of [social-media-skills](https://github.com/social-media-skills/skills) and [advertising-skills](https://github.com/mbfinotti/advertising-skills), whose ideas on hooks helped shape the story test.

## Made by

**Hiro**, from [Azukr](https://azukr.com), AI systems engineering in Tokyo.

[Instagram @hrxm](https://instagram.com/hrxm) · [azukr.com](https://azukr.com)

Your Reel is ready? Leave a ⭐ and tag [@hrxm](https://instagram.com/hrxm).
