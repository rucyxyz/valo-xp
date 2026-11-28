# tools/grab.py
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cv2
import capture

if len(sys.argv) < 2:
    sys.exit("usage: python -m tools.grab <name> [x y w h]")

name = sys.argv[1]
os.makedirs("templates", exist_ok=True)
os.makedirs("dump", exist_ok=True)

frame = capture.grab_full()
cv2.imwrite("dump/frame.png", frame)

if len(sys.argv) == 6:
    x, y, w, h = map(int, sys.argv[2:6])
else:
    print("ドラッグで囲んで Enter")
    x, y, w, h = cv2.selectROI("grab", frame, showCrosshair=True)
    if w < 4 or h < 4:
        sys.exit("選択なし")

crop = frame[y:y+h, x:x+w]
time.sleep(1.0)
frame2 = capture.grab_full()
cv2.imwrite("dump/frame2.png", frame2)

score = 0.0
if frame2.shape[0] >= h and frame2.shape[1] >= w:
    score = float(cv2.matchTemplate(frame2, crop, cv2.TM_CCOEFF_NORMED).max())

ok = score >= 0.82
cv2.imwrite(f"templates/{name}.png", crop)
print(f"{name}: {w}x{h} std={crop.std():.1f} score={score:.3f} "
      + ("PASS" if ok else "FAIL ← 座標を変えて再実行"))

ann = frame2.copy()
if ok:
    r = cv2.matchTemplate(frame2, crop, cv2.TM_CCOEFF_NORMED)
    _, _, _, loc = cv2.minMaxLoc(r)
    cv2.rectangle(ann, loc, (loc[0]+w, loc[1]+h), (0, 0, 255), 2)
cv2.imwrite("dump/annotated.png", ann)

cv2.namedWindow("crop", cv2.WINDOW_NORMAL)
cv2.imshow("crop", cv2.resize(crop, None, fx=4, fy=4,
                              interpolation=cv2.INTER_NEAREST))
cv2.waitKey(0)
