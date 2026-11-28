import argparse
import ctypes
import os
import random
import sys
import time
import keyboard
import numpy as np
import cv2
from PIL import ImageGrab
import win32api
import win32con

# ==========================================
# 設定 (旧 config.py)
# ==========================================
SCREEN_W, SCREEN_H = 1920, 1080
TEMPLATE_THRESH = 0.82

MAX_MATCHES = 0
MAX_MINUTES = 0

AFK_MIN, AFK_MAX = 6.0, 11.0
T_AGENT, T_END = 30, 200

# ==========================================
# 画面キャプチャ (旧 capture.py)
# ==========================================
def grab_full():
    img = ImageGrab.grab(bbox=(0, 0, SCREEN_W, SCREEN_H))
    frame = np.array(img)
    return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

# ==========================================
# 入力操作 (旧 inputs.py)
# ==========================================
DRY = False

def click(x, y):
    if DRY: return
    win32api.SetCursorPos((x, y))
    time.sleep(0.05)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    time.sleep(0.05)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    print(f"[INPUT] Clicked ({x}, {y})")

def jiggle():
    if DRY:
        print("[dry] jiggle")
        return
    key = random.choice(['w', 'a', 's', 'd', 'space'])
    keyboard.send(key)
    print(f"[INPUT] Jiggle: {key}")

# ==========================================
# 画像認識 (旧 vision.py)
# ==========================================
def match_template(frame, name):
    tpl_path = f"templates/{name}.png"
    if not os.path.exists(tpl_path):
        return None
    tpl = cv2.imread(tpl_path)
    if tpl is None: return None
    if frame.shape[0] < tpl.shape[0] or frame.shape[1] < tpl.shape[1]:
        return None

    res = cv2.matchTemplate(frame, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if mx >= TEMPLATE_THRESH:
        return (loc[0] + tpl.shape[1] // 2, loc[1] + tpl.shape[0] // 2)
    return None

# ==========================================
# メインロジック (旧 main.py)
# ==========================================
STATE = {"run": True}
st = {"mode": "QUEUE", "t": 0.0, "matches": 0, "last_click": 0.0, "next_jiggle": 0.0}
start_ts = time.time()

def can_click(cd=2.5):
    if time.time() - st["last_click"] < cd:
        return False
    st["last_click"] = time.time()
    return True

def set_mode(m):
    st["mode"] = m
    st["t"] = time.time()
    print(f"[STATE] Changed to: {m}")

def tick():
    now = time.time()
    
    # 終了判定
    if (MAX_MATCHES and st["matches"] >= MAX_MATCHES) or \
       (MAX_MINUTES and now - start_ts > MAX_MINUTES * 60):
        print(f"\n[END] {st['matches']} matches / {int(now-start_ts)} sec")
        STATE["run"] = False
        return

    frame = grab_full()
    m = st["mode"]

    # --- 優先シグナル ---
    if (h := match_template(frame, "continue")):
        if st["mode"] != "END":
            st["matches"] += 1
            print(f"[{st['matches']}] Match Ended")
            set_mode("END")
        if can_click(2.0):
            click(h[0], h[1])
        return

    if (h := match_template(frame, "lockin")):
        if can_click(1.5):
            click(h[0], h[1]); print("[AGENT] Lock-in"); set_mode("LOADING")
        return

    # --- 状態遷移 ---
    if m == "SYNC":
        if match_template(frame, "play"):
            set_mode("MENU")
        elif now - st["t"] > 5:
            keyboard.send("esc")
            set_mode("SYNC")

    elif m == "MENU":
        if can_click(3.0):
            h = match_template(frame, "play")
            if h:
                click(h[0], h[1]); set_mode("QUEUE")
            else:
                set_mode("SYNC")

    elif m == "QUEUE":
        h = match_template(frame, "queue")
        if h and can_click(2.0):
            click(h[0], h[1]); print("[QUEUE] Clicked FIND MATCH")
            set_mode("AGENT")
        elif now - st["t"] > 10:
            print("[QUEUE] Timeout, retrying...")
            set_mode("SYNC")

    elif m == "AGENT":
        h = match_template(frame, "agent")
        if h and can_click(1.0):
            click(h[0], h[1])
        if now - st["t"] > T_AGENT:
            set_mode("LOADING")

    elif m == "LOADING":
        if now - st["t"] > 25:
            print("[MATCH] In-game (Timer started)")
            set_mode("MATCH")

    elif m == "MATCH":
        if now >= st["next_jiggle"]:
            jiggle()
            st["next_jiggle"] = now + random.uniform(AFK_MIN, AFK_MAX)
        if now - st["t"] > T_END:
            print("[MATCH] Timeout, escaping...")
            if not DRY: keyboard.send("esc")
            set_mode("SYNC")

    elif m == "END":
        if match_template(frame, "play"):
            set_mode("MENU")
        elif now - st["t"] > T_END:
            set_mode("SYNC")

def main():
    global MAX_MATCHES, MAX_MINUTES, DRY
    
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="Dry run without input")
    ap.add_argument("--matches", type=int, default=0)
    ap.add_argument("--minutes", type=int, default=0)
    a = ap.parse_args()
    
    MAX_MATCHES, MAX_MINUTES = a.matches, a.minutes
    DRY = a.dry

    set_mode("QUEUE")  
    
    keyboard.add_hotkey("ctrl+alt+q", lambda: STATE.__setitem__("run", False))
    print("Start. ctrl+alt+q = Stop. Please focus Valorant window.")

    try:
        while STATE["run"]:
            tick()
            time.sleep(0.12)
    except KeyboardInterrupt:
        pass
    finally:
        sys.exit(0)

if __name__ == "__main__":
    main()
