# Install Reel Editor

By Hiro, from [Azukr](https://azukr.com) · [Instagram @hrxm](https://instagram.com/hrxm) · [GitHub](https://github.com/hrxm/reel-editor)

## Setup

Instructions for Claude Code. Tell the user what you are going to install and wait for a yes.

1. Download and unpack the skill. If an older version is there, the new files replace it; the user's choices are kept. The second command is the backup, in case there is no release file.

   ```bash
   mkdir -p ~/.claude/skills && cd "$(mktemp -d)"
   if curl -fsSL -o kit.zip https://github.com/hrxm/reel-editor/releases/latest/download/reel-editor.zip; then
     unzip -oq kit.zip -d ~/.claude/skills
   else
     curl -fsSL https://github.com/hrxm/reel-editor/archive/refs/heads/main.tar.gz | tar -xz
     cp -R reel-editor-main/skills/reel-editor ~/.claude/skills/
   fi
   ls ~/.claude/skills/reel-editor
   ```

   On Windows without `unzip`, use `tar -xf kit.zip -C "$HOME/.claude/skills"`. Come back to the user's folder afterwards.

2. Read `~/.claude/skills/reel-editor/references/setup.md` and install what is missing: FFmpeg and uv.
3. Run `uv run ~/.claude/skills/reel-editor/scripts/setup_assets.py` and wait for `ready:`.
4. Tell the user to close and reopen Claude Code, and then to ask: `/reel-editor Edit my_video.mov`.
