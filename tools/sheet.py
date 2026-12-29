#!/usr/bin/env python3
"""Contact sheets and measurements of FINISHED files, for producer and reviewer.
  python3 tools/sheet.py card NNN   ->  /tmp/kook_look/NNN_card.jpg
  python3 tools/sheet.py reel NNN   ->  /tmp/kook_look/NNN_reel_1.jpg ... (one frame every 1.5 s)"""
import glob, json, os, re, subprocess, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = "/tmp/kook_look"
kind, no = sys.argv[1:3]; os.makedirs(O, exist_ok=True)
cap = os.path.join(ROOT, "posts" if kind == "card" else "reels", no, "caption.txt")
if kind == "card":
    f = sorted(glob.glob(f"{ROOT}/posts/{no}/slide-*.jpg")); W = Image.new("RGB", (4 * 500, 2 * 625), "white")
    for i, p in enumerate(f): W.paste(Image.open(p).resize((500, 625)), (i % 4 * 500, i // 4 * 625))
    W.save(f"{O}/{no}_card.jpg", quality=88); print(len(f), "slides", Image.open(f[0]).size, f"{O}/{no}_card.jpg")
else:
    v = f"{ROOT}/reels/{no}/reel.mp4"
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v]))
    for s in j["streams"]: print(s["codec_type"], s["codec_name"], s.get("width", ""), s.get("height", ""))
    print("length", round(float(j["format"]["duration"]), 1), "s,", round(int(j["format"]["size"]) / 1e6, 1), "MB")
    e = subprocess.run(["ffmpeg", "-i", v, "-af", "volumedetect", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    print("sound", *re.findall(r"(?:mean|max)_volume: [-\d.]+ dB", e))
    for p in glob.glob(f"{O}/{no}_reel_*.jpg"): os.remove(p)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "fps=1/1.5:start_time=0:round=near,scale=400:-1,tile=5x2:padding=6", "-q:v", "3", f"{O}/{no}_reel_%d.jpg"], check=True)
    print(*sorted(glob.glob(f"{O}/{no}_reel_*.jpg")), sep="\n")
t = open(cap, encoding="utf-8").read(); print("caption", len(t), "chars,", len(re.findall(r"#\w+", t)), "hashtags,", cap)
