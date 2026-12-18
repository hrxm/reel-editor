# Setup

Show the list to the user and wait for a yes before installing.

| Tool | Why | macOS | Windows | Linux |
|---|---|---|---|---|
| [FFmpeg](https://ffmpeg.org/download.html) | reads and writes video | `brew install ffmpeg` | `winget install --id=Gyan.FFmpeg -e` | `sudo apt install ffmpeg` |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | installs Python and the libraries by itself | `brew install uv` | `winget install --id=astral-sh.uv -e` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |

On a Mac without [Homebrew](https://brew.sh), ask the user to install it first: it asks for their password, so they must run it in their own Terminal. After installing, open a new shell and check `ffmpeg -version` and `uv --version`.

**Claude chat with a connected computer** (not Claude Code): each command on the computer stops after about 3 minutes, so transcription and render cannot run there. Copy the video once to Claude's own workspace, do all the work there, and copy the finished files back.

After that, run `setup_assets.py`, then `check_video.py` on the user's video. If it prints the size and the loudness, everything works. The first transcription also downloads the speech model, about 1.6 GB.

## Optional writing skills

They help with hooks and scripts; the editor works without them. They are made by other people (MIT licence), so tell the user and read each `SKILL.md` before installing. Copy only the folders you need into `~/.claude/skills/`.

| Skill | What we use it for | Where |
|---|---|---|
| `hook-writer` | writes several hooks with different mechanisms | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `reels-script` | structure of a Reel, works-on-mute test | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `ad-hook-analyzer` | ranks the hooks | [mbfinotti/advertising-skills](https://github.com/mbfinotti/advertising-skills) |
