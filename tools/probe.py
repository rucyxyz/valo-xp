import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2, numpy as np
import config as cfg, capture

TARGETS = ["play", "mode_spike", "mode_tdm", "mode_dm",
           "queue", "accept", "agent", "lockin", "continue"]

os.makedirs("dump", exist_ok=True)

frame = capture.grab_full()
cv2.imwrite("dump/frame.png", frame)
ann = frame.copy()

for n in TARGETS:
    tpl = cv2.imread(f"templates/{n}.png")
    if tpl is None:
        print(f"{n:12} テンプレ無し")
        continue
    if frame.shape[0] < tpl.shape[0] or frame.shape[1] < tpl.shape[1]:
        print(f"{n:12} テンプレが画面より大")
        continue

    res = cv2.matchTemplate(frame, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if not np.isfinite(mx):
        mx = 0.0

    hit = mx >= cfg.TEMPLATE_THRESH
    print(f"{n:12} score={mx:.3f} at={loc}{'  ★' if hit else ''}")

    if hit:
        cv2.rectangle(ann, loc,
                      (loc[0] + tpl.shape[1], loc[1] + tpl.shape[0]),
                      (0, 0, 255), 2)

cv2.imwrite("dump/annotated.png", ann)
print("\n保存: dump/frame.png / dump/annotated.png")
print("※ 全テンプレが同じようなスコア(0.6〜1.0)に並ぶなら、切り抜きが平坦すぎます")
