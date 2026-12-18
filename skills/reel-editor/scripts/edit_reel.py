# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.9,<5", "pillow>=10.1"]
# ///
# Reel Editor, by Hiro from Azukr (Instagram @hrxm) - https://github.com/hrxm/reel-editor
# Builds a talking-head Reel from a JSON plan. Every time in the plan refers to the RAW video.
#   uv run edit_reel.py plan.json out.mp4                     full render
#   uv run edit_reel.py plan.json test.jpg --stills 3 10 22   test images only (times of the FINAL video)
#   add --guides to the stills to see the app buttons' area in red
#   uv run edit_reel.py plan.json preview.mp4 --until 3       renders only the first 3 seconds (to approve the opening)
#   uv run edit_reel.py plan.json - --times 12.5 40.1         prints the final time of raw times (to sync boards and cards)
import json, os, subprocess, sys, tempfile
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, SR = 1080, 1920, 30, 48000
FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"   # any input size becomes 1080x1920
KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USER = os.path.join(os.path.expanduser("~"), ".reel-editor")   # fonts, music and saved preferences; survives updates of the skill
plan_path, out = sys.argv[1], sys.argv[2]
def opt(name):  # numbers after --name, or None
    if name not in sys.argv: return None
    v = []
    for x in sys.argv[sys.argv.index(name) + 1:]:
        if x.startswith("--"): break
        v.append(float(x))
    return v
GUIDES = "--guides" in sys.argv; shots, TIMES, UNTIL = opt("--stills"), opt("--times"), opt("--until")
P = json.load(open(plan_path, encoding="utf-8")); cfg = os.path.join(USER, "settings.json")
if os.path.exists(cfg):  # user's saved preferences; the plan wins
    S = json.load(open(cfg, encoding="utf-8"))
    if "brightness" in P: S.pop("color_curve", None)
    P = {**S, **P, "fonts": {**S.get("fonts", {}), **P.get("fonts", {})}}
BASE = os.path.dirname(os.path.abspath(plan_path))
def path(p):  # looks next to the plan first, then inside the kit
    for c in (p, os.path.join(BASE, p), os.path.join(USER, p), os.path.join(KIT, p)):
        if os.path.isabs(c) and os.path.exists(c): return c
    sys.exit(f"File not found: {p} (looked next to the plan and in {USER}). If it is a font or music, run setup_assets.py")
SRC, SPEED = path(P["video"]), P.get("speed", 1.2)
run = lambda a, **k: subprocess.run(a, check=True, **k)

# ---------- 1. cuts: chosen segments, minus the pauses ----------
pcm = run(["ffmpeg", "-v", "error", "-i", SRC, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
hop = SR // 100; n = len(audio) // hop
db = 20 * np.log10(np.sqrt((audio[:n * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-6)
th = P.get("pauses", {}).get("threshold_db", -44); soft = th > -55   # a high threshold eats soft endings (s, t, ch, d): leave more air
pa = {"threshold_db": th, "min_s": .35 if soft else .24, "keep_s": .13 if soft else .085, **P.get("pauses", {})}; quiet = db < pa["threshold_db"]; keep = []
FLOOR = float(np.percentile(db, 10))
for t in P["segments"]:
    a, b = t["from"], t["to"]; i, cur = int(a * 100), a
    while i < int(b * 100):
        if quiet[i]:
            j = i
            while j < int(b * 100) and quiet[j]: j += 1
            if not t.get("no_trim") and (j - i) / 100 > pa["min_s"]:
                e, s = i / 100 + pa["keep_s"], j / 100 - pa["keep_s"]
                if e - cur > .05: keep.append((cur, e))
                cur = s
            i = j
        else: i += 1
    if b - cur > .05: keep.append((cur, b))
def to_out(t):  # raw time -> final time (inside a cut: jumps to the next piece)
    acc, nxt = 0, None
    for a, b in keep:
        if a <= t <= b: return (acc + t - a) / SPEED
        if a > t and (nxt is None or a < nxt[0]): nxt = (a, acc)
        acc += b - a
    return (nxt[1] if nxt else acc) / SPEED
def to_raw(o):  # final time -> raw time
    o *= SPEED
    for a, b in keep:
        if o < b - a: return a + o
        o -= b - a
    return keep[-1][1] - 1 / FPS
HOLD = P.get("hold_end_s", 0)   # holds the last frame
DUR = sum(b - a for a, b in keep) / SPEED + HOLD; NF = int(DUR * FPS)
print(f"{len(keep)} pieces, final length {DUR:.1f}s")
if not shots and TIMES is None and out != "-":   # the cuts, for check_words.py
    json.dump({"video": SRC, "speed": SPEED, "keep": keep, "threshold_db": pa["threshold_db"]}, open(out.rsplit(".", 1)[0] + "_cuts.json", "w"), indent=0)
if TIMES is not None:
    for t in TIMES: print(f"raw {t:.2f} -> final {to_out(t):.2f}")
    sys.exit()
if UNTIL: DUR = min(DUR, UNTIL[0]); NF = int(DUR * FPS); print(f"preview: first {DUR:.1f}s only")

# ---------- 2. text ----------
DEF = {"title": "fonts/BowlbyOne-Regular.ttf", "caption": "fonts/Commissioner.ttf"}
CJK = lambda t: any("\u3040" <= ch <= "\u9fff" or "\uff00" <= ch <= "\uffef" for ch in t)
def has_cjk(file):  # does this font draw Japanese? (a missing letter looks like the empty box)
    f = ImageFont.truetype(file, 40)
    def ink(ch): im = Image.new("L", (64, 64)); ImageDraw.Draw(im).text((8, 4), ch, font=f, fill=255); return im.tobytes()
    return ink("漢") != ink("\uffff") and ink("あ") != ink("\uffff")
def font(name, size, text=""):
    file = path(P.get("fonts", {}).get(name, DEF[name]))
    if CJK(text) and not has_cjk(file): file = path("fonts/NotoSansJP.ttf")   # Japanese inside a caption: use a font that has it
    f = ImageFont.truetype(file, size)
    try:  # variable font: uses the weight set in the plan
        f.set_variation_by_axes([min(a["maximum"], P.get("caption_weight", 740)) if b"eight" in a["name"] else a["default"] for a in f.get_variation_axes()])
    except OSError: pass
    return f
def text_img(text, f, fill, gap=1.12, rot=0, tilt=0):  # text with a soft drop shadow
    lines = text.split("\n"); asc, desc = f.getmetrics(); lh = int((asc + desc) * gap * .86)
    w = int(max(f.getlength(l) for l in lines)) + 80; h = lh * len(lines) + 80
    def draw(c):
        im = Image.new("RGBA", (w, h), (*c[:3], 0)); d = ImageDraw.Draw(im)
        for i, l in enumerate(lines): d.text(((w - f.getlength(l)) / 2, 40 + i * lh), l, font=f, fill=c)
        return im.rotate(rot, Image.BICUBIC, expand=True) if rot else im
    fg = np.array(draw((*fill, 255)))
    if tilt:  # lines climb to the right, letters stay upright
        k = np.tan(np.radians(tilt)); fg = cv2.warpAffine(fg, np.float32([[1, 0, 0], [-k, 1, k * fg.shape[1] / 2]]), fg.shape[1::-1], flags=cv2.INTER_LINEAR)
    base = fg[..., 3]; mv = lambda dy: np.roll(base, dy, 0)
    sh = np.maximum(cv2.GaussianBlur(mv(5), (0, 0), 4).astype(np.float32) * .95, cv2.GaussianBlur(mv(9), (0, 0), 13).astype(np.float32) * .9)
    sh = np.minimum(sh, 225) / 255; a = fg[..., 3].astype(np.float32) / 255; A = a + sh * (1 - a)
    rgb = fg[..., 2::-1].astype(np.float32) * a[..., None]
    ys, xs = np.where(fg[..., 3] > 90); box = (xs.min() - w / 2, ys.min() - fg.shape[0] / 2, xs.max() + 1 - w / 2, ys.max() + 1 - fg.shape[0] / 2) if len(ys) else (0, 0, 0, 0)
    if rot: box = (box[0] + (w - fg.shape[1]) / 2, box[1], box[2] + (w - fg.shape[1]) / 2, box[3])
    return rgb, A[..., None], box   # premultiplied colour (BGR), alpha, ink box around the centre
def paste(fr, img, cx, cy, scale=1.0, op=1.0):
    rgb, a = img[:2]
    if abs(scale - 1) > .004:
        s = (max(2, int(rgb.shape[1] * scale)), max(2, int(rgb.shape[0] * scale)))
        rgb, a = cv2.resize(rgb, s), cv2.resize(a, s)[..., None]
    h, w = a.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    r, a = rgb[y0 - y:y1 - y, x0 - x:x1 - x] * op, a[y0 - y:y1 - y, x0 - x:x1 - x] * op
    fr[y0:y1, x0:x1] = np.clip(fr[y0:y1, x0:x1] * (1 - a) + r, 0, 255).astype(np.uint8)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
pop = lambda x: 1 if x >= 1 else 1 + 0.35 * (1 - ease(x)) * np.cos(x * 5)   # bouncy entrance
YEL = tuple(P.get("highlight_color", [255, 221, 51])); CAP_Y, TIT_Y = P.get("caption_y", 1335), P.get("title_y", 395)
# Safe area: text stays inside, so the app's buttons never cover it. Measured on Instagram Reels (see references/safe-areas.md)
SA = {"top": 250, "left": 90, "right": 990, "buttons_from": 1060, "buttons_left": 880, "bottom": 1420, **P.get("safe_area", {})}
half = lambda y: min(W / 2 - SA["left"], (SA["buttons_left"] if y > SA["buttons_from"] else SA["right"]) - W / 2)   # text is centred
def wrap(t, f, width):  # one line if it fits, else the most even split in two
    if "\n" in t or f.getlength(t) <= width: return t
    ws = t.split(" "); cut = lambda i: (" ".join(ws[:i]), " ".join(ws[i:]))
    if len(ws) < 2: i = len(t) // 2; return t[:i] + "\n" + t[i:]   # Japanese and other text without spaces
    return "\n".join(min((cut(i) for i in range(1, len(ws))), key=lambda p: max(map(f.getlength, p))))
def fit(text, name, size, y, **k):  # shrinks the text until it fits the safe width
    while True:
        im = text_img(text, font(name, size, text), **k)
        if max(-im[2][0], im[2][2]) <= half(y) + 2 or size < 30: return im, size
        size -= 2
def place(im, y):  # moves the text up or down until it is inside the safe height
    t, b = im[2][1], im[2][3]
    return min(max(y, SA["top"] - t), SA["bottom"] - b)
titles = []
for t in P.get("titles", []):
    im, z = fit(t["text"], "title", P.get("title_size", 62), TIT_Y, fill=(255, 255, 255), gap=P.get("title_line_gap", .98), tilt=P.get("title_tilt", 1.7))
    if z < P.get("title_size", 62) * .75: print(f"NOTE: title made much smaller to fit, break the line or shorten it: {t['text']!r}")
    titles.append((to_out(t["from"]), im, place(im, TIT_Y)))
fl = font("caption", P.get("caption_size", 66)); caps = []
for s, t, *k in P.get("captions", []):
    big = bool(k and k[0] == "highlight"); t = t if big else wrap(t, font("caption", P.get("caption_size", 66), t), 2 * half(CAP_Y)); size = P.get("highlight_size", 150) if big else P.get("caption_size", 66)
    im, z = fit(t, "title" if big else "caption", size, CAP_Y, fill=YEL if big else (255, 255, 255), rot=4 if big else 0)
    if not big and z < size * .9: print(f"NOTE: caption too long, split it: {t!r}")
    caps.append([to_out(s), im, big, place(im, CAP_Y), 985 - im[2][1]])   # last value: just below the split-screen line
zooms = sorted([(to_out(a), z0, z1) for a, z0, z1 in P.get("zooms", [])], key=lambda z: z[0])
titles.sort(key=lambda t: t[0]); caps.sort(key=lambda c: c[0])

# ---------- 3. B-roll ----------
def load_broll(b):
    n_ = int((b["o1"] - b["o0"]) * FPS) + 3; cx = b.get("center_x", .5)
    vf = f"fps={FPS},scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960:(iw-1080)*{cx}:(ih-960)/2,format=bgr24"
    raw = run(["ffmpeg", "-v", "error", "-ss", str(b.get("clip_start", 0)), "-i", path(b["clip"]), "-frames:v", str(n_), "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 960, 1080, 3)
brolls = []
for b in P.get("broll", []):
    b["o0"], b["o1"] = to_out(b["from"]), to_out(b["to"]); b["fr"] = load_broll(b); brolls.append(b)
TR = .2   # split-screen transition, seconds

# ---------- 4. draw each frame ----------
cc, br = P.get("color_curve"), P.get("brightness", 0)   # both empty: original colour
if not cc and br:  # lifts the midtones by br %, keeps black and white in place
    v = np.arange(256); c_ = 255 * (v / 255) ** (np.log(110 * (1 + br / 100) / 255) / np.log(110 / 255)); cc = {"in": v, "b": c_, "g": c_, "r": c_}
lut = np.stack([np.interp(np.arange(256), cc["in"], cc[c]) if cc else np.arange(256) for c in "bgr"], -1).astype(np.uint8).reshape(1, 256, 3)
face = {"x": 540, "y": 800, "split_top": 440, **P.get("face", {})}
AX, AY = face["x"], face["y"]; DY = 960 - face["split_top"]
def frame(src, o):
    z = 1.0
    for i, (t0, z0, z1) in enumerate(zooms):
        if o >= t0 - 1e-3:
            t1 = zooms[i + 1][0] if i + 1 < len(zooms) else DUR
            z = z0 + (z1 - z0) * (o - t0) / max(t1 - t0, .1)
    if P.get("opening_punch", True) and o < .4: z += .22 * (1 - ease(o / .4))
    s, cur = 0, None
    for b in brolls:
        if b["o0"] - 1e-3 <= o < b["o1"]:
            cur = b; s = min(ease((o - b["o0"]) / TR), ease((b["o1"] - o) / TR))
    z = z * (1 - s) + 1.0 * s
    ty = min(0, max(AY - AY * z, H - H * z)) ; tx = min(0, max(AX - AX * z, W - W * z))
    fr = cv2.warpAffine(cv2.LUT(src, lut), np.float32([[z, 0, tx], [0, z, ty + DY * s]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if cur is not None and s > 0:
        hb = int(960 * s); bf = cur["fr"][min(int((o - cur["o0"]) * FPS), len(cur["fr"]) - 1)]
        fr[:hb] = bf[960 - hb:]
        if hb > 6: fr[hb - 6:hb] = 255
    act = [x for x in titles if o >= x[0] - 1e-3]
    if act and s < .98: paste(fr, act[-1][1], W / 2, act[-1][2], pop((o - act[-1][0]) / .3), 1 - s)   # hidden during split screen
    act = [x for x in caps if o >= x[0] - 1e-3]
    if act:
        t0, img, big, y, y_split = act[-1]
        yy = y * (1 - s) + y_split * s; b = img[2]
        room = min(half(yy) / max(-b[0], b[2], 1), (yy - SA["top"]) / max(-b[1], 1), (SA["bottom"] - yy) / max(b[3], 1))   # the bounce never leaves the safe area
        if img[1].shape[1] > 90: paste(fr, img, W / 2, yy, min(pop((o - t0) / .22), max(room, 1)) if big else 1)
    return fr

tmp = tempfile.mkdtemp(); vid = os.path.join(tmp, "v.mp4")
if shots:
    for s in shots:
        raw = run(["ffmpeg", "-v", "error", "-ss", f"{to_raw(s):.3f}", "-i", SRC, "-frames:v", "1", "-vf", f"{FIT},format=bgr24", "-f", "rawvideo", "-"], capture_output=True).stdout
        fr = frame(np.frombuffer(raw, np.uint8).reshape(H, W, 3), s)
        if GUIDES:
            m = np.ones((H, W), bool); m[SA["top"]:SA["bottom"], SA["left"]:SA["right"]] = False; m[SA["buttons_from"]:SA["bottom"], SA["buttons_left"]:] = True
            fr[m] = (fr[m] * .55 + np.array([40, 40, 225]) * .45).astype(np.uint8)
        name = f"{out.rsplit('.', 1)[0]}_{s:05.2f}.jpg"; os.makedirs(os.path.dirname(os.path.abspath(name)), exist_ok=True)
        if not cv2.imwrite(name, fr): sys.exit(f"Could not save {name}")
        print("still:", name)
    sys.exit()
def open_at(q):  # decoder starting at raw frame q
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{q / FPS:.4f}", "-i", SRC, "-vf", f"fps={FPS},{FIT},format=bgr24", "-f", "rawvideo", "-"],
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 2)
dec = None
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "17",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", vid], stdin=subprocess.PIPE)
pos, src = -1, None
for i in range(NF):
    o = i / FPS; want = int(round(to_raw(o) * FPS))
    if dec is None or want < pos or want > pos + 90:   # big jump or going back in time: reopen
        if dec: dec.kill()
        dec, pos = open_at(want), want - 1
    while pos < want:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        src = buf; pos += 1
    enc.stdin.write(frame(np.frombuffer(src, np.uint8).reshape(H, W, 3), o).tobytes())
enc.stdin.close(); enc.wait(); dec.kill()

# ---------- 5. audio: join, speed up without changing pitch, clean, level ----------
fade = int(.008 * SR); parts = []
xfades = {t["from"] for t in P["segments"] if t.get("crossfade")}; prev_end = None   # crossfade: blends the waves when the cut is inside a vowel
for k_, (a, b) in enumerate(keep):
    p = audio[int(a * SR):int(b * SR)].copy(); joined = k_ + 1 < len(keep) and keep[k_ + 1][0] in xfades; r = np.linspace(0, 1, fade)
    if a in xfades:
        c = min(int(.03 * SR), len(p)); q = audio[int(prev_end * SR):int(prev_end * SR) + c]; u = np.linspace(0, 1, c); p[:c] = p[:c] * u + q * (1 - u)
    else: p[:fade] *= r
    if not joined: tail = int(.02 * SR); p[-tail:] *= np.linspace(1, 0, tail)
    prev_end = b; parts.append(p)
voice = os.path.join(tmp, "voice.raw"); np.concatenate(parts).astype(np.float32).tofile(voice)
filters = run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
tempo = f"rubberband=tempo={SPEED}:pitchq=quality:formant=preserved:window=standard:transients=mixed:detector=soft" if " rubberband " in filters else f"atempo={SPEED}"
vo = {"denoise": "auto", **P.get("voice", {})}
dn = vo["denoise"] is True or (vo["denoise"] == "auto" and FLOOR > -80)   # a clean or gated mic sounds strange after noise reduction
chain = "highpass=f=70," + ("afftdn=nr=8:nf=-50," if dn else "") + tempo + ",acompressor=threshold=-24dB:ratio=2.5:attack=15:release=200:makeup=3"
print("voice:", "noise reduction on" if dn else "no noise reduction (quiet room)")
voice2 = os.path.join(tmp, "voice.f32")
run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", voice, "-af", chain, "-ar", str(SR), "-f", "f32le", voice2])
mix = np.fromfile(voice2, np.float32)[:int(DUR * SR) + 1].copy() if UNTIL else np.fromfile(voice2, np.float32).copy(); q = int(.1 * SR); mix[-q:] *= np.linspace(1, 0, q); mix = np.pad(mix, (0, int((HOLD + .1) * SR))).astype(np.float32); rng = np.random.default_rng(1)
def add(t, s, g):
    i = int(t * SR); e = min(i + len(s), len(mix)); mix[i:e] += s[:e - i] * g
if P.get("sound_effects", True):
    ref = np.sqrt((mix ** 2).mean()); x = np.arange(int(.25 * SR)) / SR
    ws = np.convolve(rng.standard_normal(len(x)), np.ones(14) / 14, "same") * np.sin(np.pi * x / .25) ** 2; ws /= np.abs(ws).max()
    pp = np.sin(2 * np.pi * (520 * x + 300 * x ** 2)) * np.exp(-x * 38)
    for b in brolls: add(max(b["o0"] - .08, 0), ws, ref * 1.5)
    for t, _, big, *_ in caps:
        if big: add(t, pp, ref * 1.1)
mu = P.get("music")
if mu:  # background music: ducks by itself while there is speech
    m_ = run(["ffmpeg", "-v", "error", "-ss", str(mu.get("start", 0)), "-t", str(len(mix) / SR), "-i", path(mu["file"]), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    m_ = np.frombuffer(m_, np.float32).copy()
    if 0 < len(m_) < len(mix):   # track shorter than the video: loop it with a 1 s crossfade instead of stopping
        print("NOTE: the music is shorter than the video, so it loops")
        xf = min(SR, len(m_) // 4); r_ = np.linspace(0, 1, xf); out_ = m_.copy()
        while len(out_) < len(mix): out_ = np.concatenate([out_[:-xf], out_[-xf:] * (1 - r_) + m_[:xf] * r_, m_[xf:]])
        m_ = out_
    m_ = np.pad(m_[:len(mix)], (0, max(0, len(mix) - len(m_))))
    voice_rms = np.sqrt((mix ** 2).mean()); m_ *= voice_rms / (np.sqrt((m_ ** 2).mean()) + 1e-9)
    h_ = SR // 50; nb = len(mix) // h_ + 1; env = np.array([np.sqrt((mix[i * h_:(i + 1) * h_] ** 2).mean()) if i * h_ < len(mix) else 0 for i in range(nb)])
    speech = np.array([env[max(0, i - 8):i + 18].max() > voice_rms * .25 for i in range(nb)]).astype(float)   # holds between words
    speech = np.convolve(np.pad(speech, 12, "edge"), np.ones(25) / 25, "valid")
    g_db = np.interp(np.arange(len(mix)) / h_, np.arange(nb), mu.get("pause_db", -19) + (mu.get("speech_db", -26) - mu.get("pause_db", -19)) * speech)
    m_ *= 10 ** (g_db / 20); fi, fo = int(.08 * SR), int(mu.get("fade_out_s", .8) * SR); m_[:fi] *= np.linspace(0, 1, fi); m_[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    mix = (mix + m_).astype(np.float32)
mix.tofile(voice2)
inp = ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", voice2]
def loudness(af):  # integrated loudness of the final stereo sound with this filter
    log = run(["ffmpeg", "-hide_banner", *inp, "-af", af + ",aformat=channel_layouts=stereo,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(log.rsplit("I:", 1)[1].split()[0])
gain = 0.0   # plain gain plus a peak limiter, measured twice: lands on -14 LUFS (loudnorm alone fell back to its dynamic mode, about -15.5)
for _ in range(3):
    af = f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=2:release=60:level=false"; got = loudness(af)
    if abs(got + 14) < .3: break
    gain += -14 - got
print(f"loudness {got:.1f} LUFS")
run(["ffmpeg", "-v", "error", "-y", "-i", vid, *inp, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
     "-map_metadata", "-1", "-shortest", "-movflags", "+faststart", out])
def stamp(t): return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t % 1 * 1000):03d}"
cues = sorted((to_out(s_), t) for s_, t, *_ in P.get("captions", []) if t.strip() and to_out(s_) < DUR)   # from the plan's captions, which were checked by hand
with open(out.rsplit(".", 1)[0] + ".srt", "w", encoding="utf-8") as f_:
    for n_, (t0, t) in enumerate(cues):
        t1 = next((c[0] for c in caps if c[0] > t0 + .01), DUR)
        f_.write(f"{n_ + 1}\n{stamp(max(t0, 0))} --> {stamp(min(t1, DUR))}\n{t}\n\n")
print("done:", out, "and", out.rsplit(".", 1)[0] + ".srt")
