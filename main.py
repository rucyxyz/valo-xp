import argparse, time, sys, threading
import keyboard
import config as cfg, capture, inputs, vision

STATE = {"run": True, "firing": False}
# 最新UIではホーム画面とモード選択画面が統合されているため、初期状態をMODEにする
st = {"mode": "MODE", "t": 0.0, "matches": 0, "last_click": 0.0, "next_jiggle": 0.0}
start_ts = time.time()


def can_click(cd=2.5):
    if time.time() - st["last_click"] < cd:
        return False
    st["last_click"] = time.time()
    return True


def set_mode(m):
    st["mode"] = m
    st["t"] = time.time()


def aim_thread():
    while STATE["run"]:
        if not cfg.AIM_ASSIST or st["mode"] != "MATCH":
            if STATE["firing"]:
                inputs.pdi.mouseUp(); STATE["firing"] = False
            time.sleep(0.05); continue
        f = capture.grab_center()
        h, w = f.shape[:2]
        t = vision.detect_enemy(f)
        if t:
            dx, dy = t[0] - w // 2, t[1] - h // 2
            d = (dx * dx + dy * dy) ** 0.5
            if d > 4:
                lim = min(cfg.MAX_STEP_PX, abs(d) * 0.9)
                inputs.move_rel(max(-lim, min(lim, dx * cfg.AIM_SENS)),
                                max(-lim, min(lim, dy * cfg.AIM_SENS)))
            if d <= cfg.FIRE_ZONE_PX and not STATE["firing"]:
                inputs.pdi.mouseDown(); STATE["firing"] = True
            elif STATE["firing"] and d > cfg.RELEASE_PX:
                inputs.pdi.mouseUp(); STATE["firing"] = False
        elif STATE["firing"]:
            inputs.pdi.mouseUp(); STATE["firing"] = False
        time.sleep(0.008)


def tick():
    now = time.time()
    if (cfg.MAX_MATCHES and st["matches"] >= cfg.MAX_MATCHES) or \
       (cfg.MAX_MINUTES and now - start_ts > cfg.MAX_MINUTES * 60):
        print(f"\n[END] {st['matches']} matches / {int(now-start_ts)} sec")
        STATE["run"] = False
        return

    frame = capture.grab_full()

    # --- Priority Signals ---
    # accept(受諾)画面はValorantに存在しないため削除
    
    if (h := vision.match_template(frame, "lockin")):
        if can_click(1.5):
            inputs.click(h[0], h[1]); print("[AGENT] Lock-in"); set_mode("LOADING")
        return
    if (h := vision.match_template(frame, "continue")):
        if st["mode"] != "END":
            st["matches"] += 1
            print(f"[{st['matches']}] Match Ended")
            set_mode("END")
        if can_click(2.0):
            inputs.click(h[0], h[1])
        return

    m = st["mode"]

    if m == "SYNC":
        # もしplayテンプレートが見つかればメニューへ（互換性のため残す）
        if vision.match_template(frame, "play"):
            set_mode("MENU")
        elif now - st["t"] > 5:
            keyboard.send("esc")
            set_mode("SYNC")

    elif m == "MENU":
        if can_click(3.0):
            h = vision.match_template(frame, "play")
            if h:
                inputs.click(h[0], h[1]); set_mode("MODE")
            else:
                set_mode("SYNC")

    elif m == "MODE":
        h = vision.match_template(frame, f"mode_{cfg.MODE}")
        if h and can_click(2.0):
            inputs.click(h[0], h[1]); print("[MODE] Clicked SPIKE RUSH"); set_mode("QUEUE")
        elif now - st["t"] > 8:
            keyboard.send("esc"); set_mode("SYNC")

    elif m == "QUEUE":
        h = vision.match_template(frame, "queue")
        if h and can_click(2.0):
            inputs.click(h[0], h[1]); print("[QUEUE] Clicked FIND MATCH")
            # 受諾画面はないので、直接エージェント選択（またはロード）へ移行
            set_mode("AGENT")
        elif now - st["t"] > 10:
            set_mode("SYNC")

    elif m == "AGENT":
        h = vision.match_template(frame, "agent")
        if h and can_click(1.0):
            inputs.click(h[0], h[1])
        if now - st["t"] > cfg.T_AGENT:
            set_mode("LOADING")

    elif m == "LOADING":
        if now - st["t"] > 25:
            print("[MATCH] In-game (Timer started)")
            set_mode("MATCH")

    elif m == "MATCH":
        if now >= st["next_jiggle"]:
            inputs.jiggle()
            print("[MATCH] Jiggle (AFK avoidance)")
            import random
            st["next_jiggle"] = now + random.uniform(cfg.AFK_MIN, cfg.AFK_MAX)
        if now - st["t"] > cfg.T_END:
            keyboard.send("esc"); set_mode("SYNC")

    elif m == "END":
        if vision.match_template(frame, "play"):
            set_mode("MENU")
        elif now - st["t"] > cfg.T_END:
            set_mode("SYNC")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="Dry run without input")
    ap.add_argument("--aim", action="store_true")
    ap.add_argument("--matches", type=int, default=0)
    ap.add_argument("--minutes", type=int, default=0)
    a = ap.parse_args()
    cfg.MAX_MATCHES, cfg.MAX_MINUTES = a.matches, a.minutes
    cfg.AIM_ASSIST = a.aim
    inputs.DRY = a.dry

    set_mode("MODE")  # 最新UI用に初期状態をMODEに変更
    threading.Thread(target=aim_thread, daemon=True).start()
    keyboard.add_hotkey("ctrl+alt+q", lambda: STATE.__setitem__("run", False))
    print("Start. ctrl+alt+q = Stop. Please focus Valorant window.")

    try:
        while STATE["run"]:
            tick()
            time.sleep(0.12)
    except KeyboardInterrupt:
        pass
    finally:
        try: inputs.pdi.mouseUp()
        except Exception: pass
        sys.exit(0)


if __name__ == "__main__":
    main()
