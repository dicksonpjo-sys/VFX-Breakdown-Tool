"""Makes a small synthetic shot so you can test the tool before using real footage.

    python tools/make_test_shot.py  <folder>

Creates <folder>/INPUT/plate_v001.mov (ProRes HQ, 3 s, 24 fps), <folder>/ASSETS/ (an AI-style
1080p-ish clip to be upscaled and a paint-over PNG with alpha) and <folder>/OUTPUT/comp_v001.mov
(the 'graded' comp). Same layout as a shot folder inside a project.
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

root = Path(sys.argv[1] if len(sys.argv) > 1 else "test_shot")
for sub in ("INPUT", "ASSETS", "OUTPUT"):
    (root / sub).mkdir(parents=True, exist_ok=True)

run = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
run("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=24:duration=3",
    "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", str(root / "INPUT" / "plate_v001.mov"))
run("-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=24:duration=3",
    "-vf", "eq=saturation=0.5:contrast=1.3,drawbox=x=800:y=200:w=300:h=300:color=orange:t=fill",
    "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", str(root / "OUTPUT" / "comp_v001.mov"))
run("-f", "lavfi", "-i", "color=c=orange:size=640x360:rate=24:duration=2,noise=alls=40",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(root / "ASSETS" / "ai_fire_small.mp4"))
img = np.zeros((720, 1280, 4), np.uint8)
cv2.circle(img, (300, 240), 160, (0, 200, 255, 255), -1)
cv2.imwrite(str(root / "ASSETS" / "paintover.png"), img)
print(f"Test shot written to {root.resolve()}")
