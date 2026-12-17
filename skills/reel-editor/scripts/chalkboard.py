# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.9,<5", "pillow>=10.1"]
# ///
# Reel Editor, by Hiro from Azukr (Instagram @hrxm) - https://github.com/hrxm/reel-editor
# Original chalkboard clip for the top half of the split screen. Text is written from left to right.
#   uv run chalkboard.py board.json board.mp4
# board.json: {"seconds": 7, "lines": [{"text": "...", "font": "fonts/PatrickHand-Regular.ttf", "size": 84, "y": 180, "color": [255,255,255], "start": 0.1, "write_s": 0.9}]}
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); USER = os.path.join(os.path.expanduser("~"), ".reel-editor"); W, H = 1080, 960; TOP, SIDE, BOTTOM = 250, 90, 870   # safe area: the app's top bar covers the rest
rng = np.random.default_rng(3)
B = json.load(open(sys.argv[1], encoding="utf-8")); noise = lambda: rng.standard_normal((H, W)).astype(np.float32)
n = cv2.GaussianBlur(noise(), (0, 0), 40); s = cv2.GaussianBlur(noise(), (61, 1), 0)
fr = np.clip(np.array([62, 82, 38], np.float32) + (n / abs(n).max() * 12 + s / abs(s).max() * 7)[..., None], 0, 255).astype(np.uint8)
cv2.rectangle(fr, (0, 0), (W, 34), (62, 98, 140), -1); cv2.rectangle(fr, (0, H - 54), (W, H), (70, 108, 152), -1); cv2.rectangle(fr, (0, H - 54), (W, H - 48), (40, 66, 98), -1)
for x, c in ((120, (245, 245, 245)), (215, (150, 225, 250)), (310, (190, 180, 250))): cv2.rectangle(fr, (x, H - 74), (x + 72, H - 56), c, -1)
chalk = np.clip(.62 + cv2.resize(rng.random((H // 2, W // 2)).astype(np.float32), (W, H)) * .6, 0, 1); L = []
for l in B["lines"]:
    p = next((q for q in (l["font"], os.path.join(USER, l["font"]), os.path.join(KIT, l["font"])) if os.path.exists(q)), None) or sys.exit("Font not found, run setup_assets.py: " + l["font"])
    z = l["size"]; f = ImageFont.truetype(p, z)
    while f.getlength(l["text"]) > W - 2 * SIDE: z -= 2; f = ImageFont.truetype(p, z)   # shrinks to fit
    w = f.getlength(l["text"])
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).text(((W - w) / 2, l["y"] - l["size"] / 2), l["text"], font=f, fill=255); box = m.getbbox()
    if box and (box[1] < TOP or box[3] > BOTTOM): print(f"NOTE: move this line, it covers rows {box[1]}-{box[3]}, keep it between {TOP} and {BOTTOM}: {l['text']}")
    L.append((np.array(m).astype(np.float32) / 255 * chalk, (W - w) / 2, w, np.array(l.get("color", [255, 255, 255])[::-1], np.float32), l["start"], l["write_s"]))
e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
for i in range(int(B.get("seconds", 7) * 30)):
    o = fr.astype(np.float32)
    for m, x0, w, c, t0, d in L:
        k = (i / 30 - t0) / d
        if k > 0: q = (m * np.clip((x0 + w * min(k, 1.02) - np.arange(W)) / 14, 0, 1))[..., None]; o = o * (1 - q) + c * q
    e.stdin.write(o.astype(np.uint8).tobytes())
e.stdin.close(); e.wait(); print("done:", sys.argv[2])
