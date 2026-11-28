import mss, numpy as np, config as cfg

_sct = mss.mss()

def grab_full():
    return np.asarray(_sct.grab(_sct.monitors[1]))[:, :, :3].copy()

def grab_center():
    hw, hh = cfg.SEARCH_W // 2, cfg.SEARCH_H // 2
    left = max(0, cfg.SCREEN_W // 2 - hw)
    top = max(0, cfg.SCREEN_H // 2 - hh)
    w = min(cfg.SEARCH_W, cfg.SCREEN_W - left)
    h = min(cfg.SEARCH_H, cfg.SCREEN_H - top)
    raw = _sct.grab({"left": left, "top": top, "width": w, "height": h})
    return np.asarray(raw)[:, :, :3].copy()
