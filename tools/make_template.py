import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
import cv2, mss, numpy as np

if len(sys.argv) < 6:
    print("usage: python -m tools.make_template <name> <x> <y> <w> <h> [delay=3]")
    sys.exit(1)

name = sys.argv[1]
x, y, w, h = map(int, sys.argv[2:6])
delay = float(sys.argv[6]) if len(sys.argv) > 6 else 3.0

os.makedirs("templates", exist_ok=True)

print(f"{delay}秒後に撮影… 対象を表示しておいてください")
time.sleep(delay)

with mss.mss() as s:
    raw = np.asarray(s.grab(s.monitors[1]))[:, :, :3]

H, W = raw.shape[:2]
x0, y0 = max(0, x), max(0, y)
x1, y1 = min(W, x + w), min(H, y + h)

if x1 - x0 < 4 or y1 - y0 < 4:
    print(f"範囲外: x={x} y={y} w={w} h={h} (画面 {W}x{H})")
    sys.exit(1)

crop = raw[y0:y1, x0:x1]
cv2.imwrite(f"templates/{name}.png", crop)
print(f"saved templates/{name}.png  ({crop.shape[1]}x{crop.shape[0]})")

if crop.std() < 5.0:
    print(f"※ 平坦すぎます (std={crop.std():.1f})。文字やアイコンを含めて撮り直しを")
