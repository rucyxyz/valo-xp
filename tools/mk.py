import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2
import capture

# acceptグループを削除（Valorantには受諾画面が存在しないため）
GROUPS = {
    "home":   ["play"],
    "party":  ["mode_spike", "queue"],
    "agent":  ["agent", "lockin"],
    "end":    ["continue"],
}
FLAT_STD = 5.0

args = sys.argv[1:]
if not args:
    print("usage: python -m tools.mk <group|name...> [x y w h]")
    sys.exit(1)

names, coords, i = [], None, 0
while i < len(args):
    if i and len(args) - i >= 4 and all(a.lstrip("-").isdigit() for a in args[i:i+4]):
        coords = tuple(int(v) for v in args[i:i+4])
        break
    names += GROUPS.get(args[i], [args[i]])
    i += 1

os.makedirs("templates", exist_ok=True)
os.makedirs("dump", exist_ok=True)

frame = capture.grab_full()
cv2.imwrite("dump/frame.png", frame)

def save(n, box):
    x, y, w, h = box
    crop = frame[y:y+h, x:x+w]
    cv2.imwrite(f"templates/{n}.png", crop)
    print(f"  saved templates/{n}.png ({w}x{h})")

# 座標直指定モード
if coords and len(names) == 1:
    save(names[0], coords)
    sys.exit(0)

print("ドラッグで選択 → Enter確定 / c=やり直し / r=画面撮り直し / Esc=中断")
print("※ r でゲーム側の画面を切り替えれば、1回の起動で全部撮れる\n")

for n in names:
    while True:
        ov = frame.copy()
        cv2.putText(ov, n, (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 255), 3)
        cv2.putText(ov, "drag -> Enter / c=redo / r=regrab / Esc=abort",
                    (20, 95), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)

        x, y, w, h = cv2.selectROI(f"make: {n}", ov, showCrosshair=True)
        if w < 4 or h < 4:
            print(f"{n}: スキップ")
            break

        crop = frame[y:y+h, x:x+w]
        std = float(crop.std())
        print(f"{n}: {w}x{h} std={std:.1f}")
        if std < FLAT_STD:
            print("  ※ 平坦すぎる。文字を撮り直すこと")

        cv2.namedWindow("mk", cv2.WINDOW_NORMAL)
        cv2.imshow("mk", crop)
        k = cv2.waitKey(0) & 0xFF
        cv2.destroyWindow("mk")

        if k == ord("r"):
            frame = capture.grab_full()
            cv2.imwrite("dump/frame.png", frame)
            print("  frame 再取得")
            continue
        if k == ord("c"):
            continue
        if k == 27:
            print("中断"); cv2.destroyAllWindows(); sys.exit(0)

        save(n, (x, y, w, h))
        break

cv2.destroyAllWindows()
print("\n終わったら: python -m tools.probe  で★を確認")
