# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy>=1.26,<3", "opencv-python-headless>=4.9,<5"]
# ///
# Reel Editor, by Hiro from Azukr (Instagram @hrxm) - https://github.com/hrxm/reel-editor
# Measures the raw video and suggests values for the plan.   uv run check_video.py video.mov
import json, re, subprocess, sys
import cv2, numpy as np
v = sys.argv[1]; W, H, SR = 1080, 1920, 16000
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v], capture_output=True, check=True).stdout)
vs = next(s for s in info["streams"] if s["codec_type"] == "video"); dur = float(info["format"]["duration"])
rot = next((abs(int(d["rotation"])) for d in vs.get("side_data_list", []) if "rotation" in d), 0)
w, h = (vs["height"], vs["width"]) if rot in (90, 270) else (vs["width"], vs["height"])
print(f"size {w}x{h}, {dur:.1f}s, {vs['avg_frame_rate']} fps")
if w > h: print("WARNING: horizontal video. The sides will be cropped to 9:16")
if vs.get("color_transfer") in ("arib-std-b67", "smpte2084"): print("WARNING: HDR video. Colours may look washed out: convert to SDR first, or record with HDR off")
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; hop = SR // 100
db = 20 * np.log10(np.sqrt((a[:len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-6)
floor, speech = np.percentile(db, 10), np.percentile(db, 80); thr = round(max(floor + .55 * (speech - floor), speech - 15))   # a gated mic has a very low floor: stay near the voice
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vn", "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
lufs = re.search(r"Input Integrated:\s*(\S+)", log).group(1)   # outside the f-string: Python 3.10 and 3.11 do not allow \ there
print(f"loudness {lufs} LUFS (the edit brings it to about -14)")
print(f"room noise {floor:.0f} dB, speech {speech:.0f} dB  ->  pauses.threshold_db: {thr}" + ("  (higher than -55: keep_s 0.13 and min_s 0.35 protect soft word endings)" if thr > -55 else ""))
if floor < -80: print("very quiet room or gated mic: the edit skips noise reduction, which would make the voice sound strange")
det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); found = []
for t in np.linspace(dur * .03, dur * .95, 14):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", v, "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    if len(raw) < W * H: continue
    f = det.detectMultiScale(cv2.resize(np.frombuffer(raw, np.uint8).reshape(H, W), (W // 2, H // 2)), 1.1, 6, minSize=(120, 120))
    if len(f): found.append(max(f.tolist(), key=lambda r: r[2]))
if found:
    x, y, s = np.median(np.array(found)[:, :3], 0) * 2
    print(f"face found in {len(found)}/14 frames  ->  face: {{\"x\": {x + s / 2:.0f}, \"y\": {y + s * .3:.0f}, \"split_top\": {int(np.clip(y - s * .2, 0, 960))}}}")
    if y + s * .3 > 1000: print(f"the face is low in the frame: captions at y 1335 would cover the mouth. Suggest \"caption_y\": {int(np.clip(y - s * .25 - 60, 330, 900))}, above the head")
else: print("face not found: look at a still and set face.x, face.y and face.split_top by hand")
