import cv2, numpy as np, config as cfg

def match_template(frame, name, thresh=None):
    thresh = thresh or cfg.TEMPLATE_THRESH
    tpl = cv2.imread(f"templates/{name}.png")
    if tpl is None:
        return None
    if frame.shape[0] < tpl.shape[0] or frame.shape[1] < tpl.shape[1]:
        return None
    res = cv2.matchTemplate(frame, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    if mx >= thresh:
        return (loc[0] + tpl.shape[1] // 2, loc[1] + tpl.shape[0] // 2, mx)
    return None

def find_any(frame, names, thresh=None):
    best = None
    for n in names:
        h = match_template(frame, n, thresh)
        if h and (best is None or h[2] > best[2]):
            best = (n, h[0], h[1], h[2])
    return best

def detect_enemy(frame):
    h, w = frame.shape[:2]
    cx, cy = w // 2, h // 2
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array(cfg.ENEMY_HSV_LO), np.array(cfg.ENEMY_HSV_HI))
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=2)
    mask = cv2.erode(mask, np.ones((3, 3), np.uint8), iterations=1)
    cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    best, score = None, -1
    for c in cnts:
        a = cv2.contourArea(c)
        if not (cfg.MIN_BLOB_AREA <= a <= cfg.MAX_BLOB_AREA):
            continue
        x, y, bw, bh = cv2.boundingRect(c)
        if bh / max(bw, 1) < cfg.MIN_ASPECT:
            continue
        ax, ay = x + bw // 2, y + int(bh * cfg.HEAD_BIAS)
        d = ((ax - cx) ** 2 + (ay - cy) ** 2) ** 0.5
        s = a / (d + 40.0)
        if s > score:
            score, best = s, (ax, ay)
    return best
