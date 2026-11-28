import sys, time, os, cv2, mss, numpy as np

name = sys.argv[1]
x, y, w, h = map(int, sys.argv[2:6])
os.makedirs("templates", exist_ok=True)
print("3秒後に撮影… 対象を表示しておいてください")
time.sleep(3)
with mss.mss() as s:
    raw = np.asarray(s.grab(s.monitors[1]))[:, :, :3]
cv2.imwrite(f"templates/{name}.png", raw[y:y+h, x:x+w])
print(f"saved templates/{name}.png")
