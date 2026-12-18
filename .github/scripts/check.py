# Reel Editor, by Hiro from Azukr (Instagram @hrxm). Written by Claude.
# Safety checks before a version is published. Any problem here stops the release.   python check.py
# The log is public, so it says where a problem is and never prints the text it found.
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; KIT = ROOT / "skills/reel-editor"; bad = []
files = [f for f in sorted(KIT.rglob("*")) if f.is_file() and "__pycache__" not in f.parts]
pages = [ROOT / "README.md", ROOT / "REEL_EDITOR.md", ROOT / "LICENSE", *sorted((ROOT / ".github").rglob("*.*"))]
name = lambda f: f.relative_to(ROOT).as_posix()

# 1. only the expected kind of file, and small: no video, photo, transcript or key goes in by accident
for f in files:
    if f.is_symlink() or (f.suffix not in {".md", ".py", ".json"} and f.name != "LICENSE"): bad.append(f"{name(f)}: this kind of file is not expected in the kit")
    if f.stat().st_size > 100_000: bad.append(f"{name(f)}: bigger than 100 KB")
for must in ("SKILL.md", "LICENSE", "assets/settings.json", "scripts/setup_assets.py", "scripts/transcribe.py", "scripts/edit_reel.py", "scripts/check_video.py", "scripts/check_words.py"):
    if not (KIT / must).is_file(): bad.append(f"{must}: missing")

# 2. no personal data
private = {"e-mail address": r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}", "personal folder": r"(/Users/|/home/|[A-Z]:\\Users\\)\w",
           "password or key": r"(ghp_|gho_|github_pat_|sk-|AKIA|xox[bap]-|AIza)[\w-]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY", "phone number": r"\+\d{2}[\s-]?\d[\d\s-]{7,}\d"}
for f in files + [p for p in pages if p.is_file()]:
    try: lines = f.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError: bad.append(f"{name(f)}: not a text file"); continue
    for i, line in enumerate(lines, 1):
        for what, rx in private.items():
            if re.search(rx, line): bad.append(f"{name(f)} line {i}: possible {what}")

# 3. the parts fit together
for f in files:
    s = f.read_text(encoding="utf-8", errors="replace")
    try:
        if f.suffix == ".json": json.loads(s)
        if f.suffix == ".py": compile(s, f.name, "exec")
    except (ValueError, SyntaxError): bad.append(f"{name(f)}: broken file")
    if f.suffix == ".md":
        for link in re.findall(r"\]\(([^)#\s]+)", s):
            if "://" not in link and not (f.parent / link).exists(): bad.append(f"{name(f)}: link to a missing file, {link}")
head = re.match(r"---\n(.*?)\n---\n", (KIT / "SKILL.md").read_text(encoding="utf-8") if (KIT / "SKILL.md").is_file() else "", re.S)
d = re.search(r"^description: (.+)$", head[1], re.M) if head else None
if not head or "name: reel-editor" not in head[1] or not d or len(d[1]) > 1024: bad.append("SKILL.md: name or description is wrong")
if not re.search(r'"asked": false', (KIT / "assets/settings.json").read_text(encoding="utf-8") if (KIT / "assets/settings.json").is_file() else ""): bad.append("settings.json: must start with asked = false, so each person is asked")

print("\n".join(["STOPPED, nothing will be published:"] + ["- " + b for b in bad]) if bad else f"ok: {len(files)} files checked"); sys.exit(bool(bad))
