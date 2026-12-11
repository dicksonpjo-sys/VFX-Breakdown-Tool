"""Makes a small synthetic shot so you can test the tool before using real footage.

    python tools/make_test_shot.py  <folder> [--tiny] [--small] [--size WxH] [--h264]

Creates <folder>/INPUT/plate_v001.mov (ProRes HQ, 3 s, 24 fps), <folder>/ASSETS/ (an AI-style
1080p-ish clip to be upscaled and a paint-over PNG with alpha) and <folder>/OUTPUT/comp_v001.mov
(the 'graded' comp). Same layout as a shot folder inside a project.

  --tiny   adds one more asset (dust_fix.mov) that changes only about 0.3 % of the picture, to test "Skip tiny assets"
  --small  640x360, 1.5 s instead of 1280x720, 3 s (quick tests)
  --size WxH  any other size, 3 s (e.g. --size 1920x1080 for speed_test.bat); an even width and height
  --h264   the final comp is H.264 (CRF 16) instead of ProRes HQ (speed_test.bat h264)
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from breakdown_tool.media import ffmpeg   # the bundled bin/ffmpeg.exe is found first, then PATH

import cv2
import numpy as np

argv = sys.argv[1:]
custom = None
if "--size" in argv:
    k = argv.index("--size")
    custom = argv[k + 1]
    del argv[k:k + 2]
args = [a for a in argv if not a.startswith("--")]
TINY, SMALL, H264 = "--tiny" in argv, "--small" in argv, "--h264" in argv
SIZE, SECS = ("640x360", "1.5") if SMALL else ("1280x720", "3")
if custom:
    SIZE, SECS = custom, "3"
root = Path(args[0] if args else "test_shot")
for sub in ("INPUT", "ASSETS", "OUTPUT"):
    (root / sub).mkdir(parents=True, exist_ok=True)

run = lambda *a: subprocess.run([ffmpeg(), "-v", "error", "-y", *a], check=True)
run("-f", "lavfi", "-i", f"testsrc2=size={SIZE}:rate=24:duration={SECS}",
    "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", str(root / "INPUT" / "plate_v001.mov"))
run("-f", "lavfi", "-i", f"testsrc2=size={SIZE}:rate=24:duration={SECS}",
    "-vf", "eq=saturation=0.5:contrast=1.3,drawbox=x=iw*0.62:y=ih*0.28:w=iw*0.23:h=ih*0.42:color=orange:t=fill",
    *(["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"] if H264 else
      ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"]), str(root / "OUTPUT" / "comp_v001.mov"))
run("-f", "lavfi", "-i", "color=c=orange:size=640x360:rate=24:duration=2,noise=alls=40",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(root / "ASSETS" / "ai_fire_small.mp4"))
img_w, img_h = (int(v) for v in SIZE.split("x"))
img = np.zeros((img_h, img_w, 4), np.uint8)
cv2.circle(img, (img_w // 4, img_h // 3), img_h // 5, (0, 200, 255, 255), -1)
cv2.imwrite(str(root / "ASSETS" / "paintover.png"), img)
if TINY:
    # the plate itself with one small square painted over it: about 0.3 % of the picture changes
    side = int(round((0.003 * img_w * img_h) ** 0.5)) - 2
    run("-f", "lavfi", "-i", f"testsrc2=size={SIZE}:rate=24:duration={SECS}",
        "-vf", f"drawbox=x={img_w // 2}:y={img_h // 2}:w={side}:h={side}:color=red:t=fill",
        "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", str(root / "ASSETS" / "dust_fix.mov"))
print(f"Test shot written to {root.resolve()}")
