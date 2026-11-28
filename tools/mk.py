import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2, numpy as np
import capture

GROUPS = {
    "home":   ["play"],
    "party":  ["mode_spike", "queue"],
    "accept": ["accept"],
    "agent":  ["agent", "lockin"],
    "end":    ["continue"],
}

if len(sys.argv) < 2:
    print("usage: python -m tools.mk <group|name...>")
    print("groups:", ", ".join(GROUPS))
    sys.exit(1)

names = []
for a in sys.argv[1:]:
    names += GROUPS.get(a, [a])

os.makedirs("templates", exist_ok=True)
os.makedirs("dump", exist_ok=True)

frame = capture.grab_full()
cv2.imwrite("dump/frame.png", frame)

print("ドラッグで選択 → Enter確定 / c=やり直し / Esc=中断")
print("※ 撮る対象を画面に出した状態で起動すること\n")

for n in names:
    while True:
        ov = frame.copy()
        cv2.putText(ov, n, (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
        cv2.putText(ov, "drag -> Enter  /  c = redo  /  Esc = abort",
                    (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)

        x, y, w, h = cv2.selectROI(f"make: {n}", ov, showCrosshair=True)
        if w < 4 or h < 4:
            print(f"{n}: スキップ")
            break

        crop = frame[y:y+h, x:x+w]
        std = float(crop.std())
        print(f"{n}: {w}x{h} std={std:.1f}")

        if std < 5.0:
            print("  ※ 平坦すぎる。cで撮り直し / Enterでこのまま採用")
            k = cv2.waitKey(0) & 0xFF
            if k in (ord("c"), 27):
                continue

        cv2.imwrite(f"templates/{n}.png", crop)
        print(f"  saved templates/{n}.png")
        break

cv2.destroyAllWindows()
print("\n終わったら: python -m tools.probe  で★を確認")
