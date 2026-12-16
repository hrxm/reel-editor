![Reel Editor for Claude Code: raw video in, Reel out](cover.png)

# Reel Editor for Claude Code

Record yourself talking. Claude turns it into a finished vertical Reel, on your own computer.

| You give | You get |
|---|---|
| One raw selfie video, with pauses, "uhh" and repeated ideas | The best lines in a clear order, with no dead air |
| | Title, captions, zooms and split-screen clips |
| | Clean voice, with music that gets quieter when you speak |

The look is yours: on the first run Claude asks about fonts, colours, brightness, pace and music, shows you examples, and remembers your answers.

## Start

You need [Claude Code](https://code.claude.com/docs/en/overview). It installs everything else for you, and asks first.

**1.** Make a folder, put your raw video inside, and open Claude Code there.

**2.** Paste this:

```text
Download https://raw.githubusercontent.com/hrxm/reel-editor/main/REEL_EDITOR.md with curl,
read it, and run its Setup section. Tell me what you are going to install before you install it.
```

**3.** Close and reopen Claude Code. Then paste this, with your file name and language:

```text
/reel-editor Edit my_video.mov. I speak English.
Show me the script you chose and some test stills before the full render.
```

**4.** Watch the result with headphones. Claude cannot hear it, so your ears do the last check.

The first run downloads about 2 GB. After that, there is nothing to pay for besides your Claude plan.

## How it works

```mermaid
flowchart LR
  A[Raw video] --> B[Transcribe] --> C[Choose the best lines] --> D[Story test] --> E[Test stills] --> F[Render] --> G[Check]
  G -->|fix| C
```

Everything is in one file, [REEL_EDITOR.md](REEL_EDITOR.md): setup, workflow, scripts and the full [style guide](REEL_EDITOR.md#style-guide), with the exact numbers for pauses, fonts, positions, zooms and sound.

## Good to know

- **Works on** macOS, Windows and Linux. The full test was done on Linux, so if something fails on your system, paste the error into Claude Code.
- **Privacy:** the video stays on your computer. The transcript and the test stills are sent to Claude.
- **Changing the look:** say "change my settings" at any time, or ask for something different in just one video.
- **Music and fonts** in the kit are free to use. The details are in [Rights](REEL_EDITOR.md#rights).

## Made by

**Hiro**, from [Azukr](https://azukr.com), AI systems engineering in Tokyo.

[Instagram @hrxm](https://instagram.com/hrxm) · [azukr.com](https://azukr.com)

Made a Reel with it? Tag [@hrxm](https://instagram.com/hrxm), I would love to see it.
