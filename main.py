import argparse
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

SCREEN_W, SCREEN_H = 1920, 1080
TEMPLATE_THRESH = 0.82
MAX_MATCHES = 0
MAX_MINUTES = 0
AFK_MIN, AFK_MAX = 2.0, 4.0
T_END = 200
DRY = False

def grab_full():
    img = ImageGrab.grab(bbox=(0, 0, SCREEN_W, SCREEN_H))
    frame = np.array(img)
    return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

def click(x, y):
    if DRY: return
    win32api.SetCursorPos((x, y))
    time.sleep(0.01)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
    win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
    print(f"[INPUT] Clicked ({x}, {y})")

def jiggle():
    if DRY:
        print("[dry] jiggle")
        return
    key = random.choice(['w', 'a', 's', 'd', 'space'])
    keyboard.send(key)
    dx = random.randint(-15, 15)
    dy = random.randint(-15, 15)
    win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, dx, dy, 0, 0)
    print(f"[INPUT] Jiggle: {key} (Mouse move {dx}, {dy})")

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

STATE = {"run": True}
st = {"mode": "QUEUE", "t": 0.0, "matches": 0, "last_click": 0.0, "next_jiggle": 0.0}
start_ts = time.time()

def can_click(cd=0.1):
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
    if (MAX_MATCHES and st["matches"] >= MAX_MATCHES) or \
       (MAX_MINUTES and now - start_ts > MAX_MINUTES * 60):
        print(f"\n[END] {st['matches']} matches / {int(now-start_ts)} sec")
        STATE["run"] = False
        return

    frame = grab_full()
    m = st["mode"]

    if m == "QUEUE":
        h = match_template(frame, "queue")
        if h and can_click():
            click(h[0], h[1]); print("[QUEUE] Clicked FIND MATCH")
            set_mode("AGENT")
            return

    elif m == "AGENT":
        for i in range(1, 10):
            h_agent = match_template(frame, f"agent{i}")
            if h_agent and can_click():
                click(h_agent[0], h_agent[1]); print(f"[AGENT] Agent {i} Selected")
                return
        
        h_lock = match_template(frame, "lockin")
        if h_lock and can_click():
            click(h_lock[0], h_lock[1]); print("[AGENT] Locked In")
            set_mode("LOADING")
            return

    elif m == "LOADING":
        if now - st["t"] > 25:
            print("[MATCH] In-game (Timer started)")
            set_mode("MATCH")

    elif m == "MATCH":
        if now >= st["next_jiggle"]:
            jiggle()
            st["next_jiggle"] = now + random.uniform(AFK_MIN, AFK_MAX)
        if now - st["t"] > T_END:
            print("[MATCH] Timeout (No ESC sent)")
            set_mode("SYNC")

    elif m == "SYNC":
        h = match_template(frame, "continue")
        if h:
            print(f"[{st['matches']}] Match Ended - Clicking PLAY AGAIN")
            st["matches"] += 1
            click(h[0], h[1])
            set_mode("QUEUE")
            return

def run_grab(args):
    os.makedirs("templates", exist_ok=True)
    os.makedirs("dump", exist_ok=True)
    name = args[0]
    frame = grab_full()
    cv2.imwrite("dump/frame.png", frame)
    
    if len(args) >= 5:
        x, y, w, h = map(int, args[1:5])
    else:
        print("ドラッグで囲んで Enter")
        x, y, w, h = cv2.selectROI("grab", frame, showCrosshair=True)
        if w < 4 or h < 4: sys.exit("選択なし")
    
    crop = frame[y:y+h, x:x+w]
    cv2.imwrite(f"templates/{name}.png", crop)
    print(f"{name}: {w}x{h} std={crop.std():.1f} saved.")

def run_probe(args):
    os.makedirs("dump", exist_ok=True)
    frame = grab_full()
    cv2.imwrite("dump/frame.png", frame)
    ann = frame.copy()
    
    targets = ["play", "mode_spike", "queue", "agent", "lockin", "continue"]
    for i in range(1, 10):
        targets.append(f"agent{i}")
        
    for n in targets:
        tpl_path = f"templates/{n}.png"
        if not os.path.exists(tpl_path):
            continue
        tpl = cv2.imread(tpl_path)
        if tpl is None: continue
        if frame.shape[0] < tpl.shape[0] or frame.shape[1] < tpl.shape[1]:
            continue
        
        res = cv2.matchTemplate(frame, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        hit = mx >= TEMPLATE_THRESH
        print(f"{n:12} score={mx:.3f} at={loc}{'  ★' if hit else ''}")
        
        if hit:
            cv2.rectangle(ann, loc, (loc[0]+tpl.shape[1], loc[1]+tpl.shape[0]), (0,0,255), 2)
            
    cv2.imwrite("dump/annotated.png", ann)
    print("\n保存: dump/frame.png / dump/annotated.png")

def main():
    global MAX_MATCHES, MAX_MINUTES, DRY
    ap = argparse.ArgumentParser()
    ap.add_argument("command", nargs="?", default="run", choices=["run", "grab", "probe"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--dry", action="store_true", help="Dry run without input")
    ap.add_argument("--matches", type=int, default=0)
    ap.add_argument("--minutes", type=int, default=0)
    a = ap.parse_args()
    
    if a.command == "grab":
        if not a.args: sys.exit("usage: python main.py grab <name> [x y w h]")
        run_grab(a.args)
        return
    if a.command == "probe":
        run_probe(a.args)
        return

    MAX_MATCHES, MAX_MINUTES = a.matches, a.minutes
    DRY = a.dry

    set_mode("QUEUE")
    keyboard.add_hotkey("ctrl+alt+q", lambda: STATE.__setitem__("run", False))
    print("Start. ctrl+alt+q = Stop. Please focus Valorant window.")

    try:
        while STATE["run"]:
            tick()
            time.sleep(0.01)
    except KeyboardInterrupt:
        pass
    finally:
        sys.exit(0)

if __name__ == "__main__":
    main()
