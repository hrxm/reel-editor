# /// script
# requires-python = ">=3.10"
# ///
# Reel Editor, by Hiro from Azukr (Instagram @hrxm) - https://github.com/hrxm/reel-editor
# Downloads the fonts and one music track to ~/.reel-editor. Safe to run again: it only gets what is missing.   uv run setup_assets.py
import pathlib, shutil, subprocess, sys
user = pathlib.Path.home() / ".reel-editor"; kit = pathlib.Path(__file__).resolve().parent.parent
G = "https://raw.githubusercontent.com/google/fonts/main/ofl/"; W = "%5Bwght%5D.ttf"; bad = 0
for name, url in {
    "fonts/BowlbyOne-Regular.ttf": G + "bowlbyone/BowlbyOne-Regular.ttf", "fonts/Anton-Regular.ttf": G + "anton/Anton-Regular.ttf",
    "fonts/ArchivoBlack-Regular.ttf": G + "archivoblack/ArchivoBlack-Regular.ttf", "fonts/Commissioner.ttf": G + "commissioner/Commissioner%5BFLAR,VOLM,slnt,wght%5D.ttf",
    "fonts/Montserrat.ttf": G + "montserrat/Montserrat" + W, "fonts/Figtree.ttf": G + "figtree/Figtree" + W, "fonts/NotoSansJP.ttf": G + "notosansjp/NotoSansJP" + W,
    "fonts/PatrickHand-Regular.ttf": G + "patrickhand/PatrickHand-Regular.ttf", "fonts/YuseiMagic-Regular.ttf": G + "yuseimagic/YuseiMagic-Regular.ttf",
    "music/funshine_cc0.mp3": "https://archive.org/download/freepd/upbeat/Funshine.mp3"}.items():
    f = user / name; f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists(): continue
    ok = subprocess.run(["curl", "-fsSL", "--retry", "5", "--retry-all-errors", "-o", str(f), url]).returncode == 0
    if not ok: f.unlink(missing_ok=True); bad += 1   # no half files
    print("downloaded" if ok else "FAILED, run this again:", name)
old = kit / "settings.json"   # first version kept the choices here
if not (user / "settings.json").exists(): shutil.copy(old if old.exists() else kit / "assets/settings.json", user / "settings.json")   # never overwrites the user's choices
missing = [t for t in ("ffmpeg", "ffprobe") if not shutil.which(t)]
print("Missing tool: " + ", ".join(missing) if missing else "ffmpeg ok"); print("ready:" if not (bad or missing) else "not ready yet:", user); sys.exit(1 if bad or missing else 0)
