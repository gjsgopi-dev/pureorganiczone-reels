#!/usr/bin/env python3
"""Turn a still into a smooth 1080x1920, 30 fps clip with a slow crop move (no credits).

Usage: python3 tools/kenburns.py <still.png> <out.mp4> <seconds> x0,y0,w0 x1,y1,w1
(x, y, w) = top-left corner and width of the 9:16 crop window in image pixels, at the start and the end.
"""
import subprocess, sys
from PIL import Image

src, out, secs, a, b = sys.argv[1:6]
a, b = ([float(v) for v in t.split(",")] for t in (a, b))
im = Image.open(src).convert("RGB")
for x, y, w in (a, b):
    if x < 0 or y < 0 or x + w > im.width or y + w * 16 / 9 > im.height:
        raise SystemExit(f"crop {x},{y},{w} is outside the {im.width}x{im.height} image")
n = max(2, round(float(secs) * 30))
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                      "-r", "30", "-i", "-", "-vf", "unsharp=5:5:0.6", "-c:v", "libx264", "-crf", "14",
                      "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
for i in range(n):
    t = i / (n - 1)
    x, y, w = (a[k] + (b[k] - a[k]) * t for k in range(3))
    p.stdin.write(im.resize((1080, 1920), Image.LANCZOS, box=(x, y, x + w, y + w * 16 / 9)).tobytes())
p.stdin.close()
if p.wait():
    raise SystemExit("ffmpeg failed")
