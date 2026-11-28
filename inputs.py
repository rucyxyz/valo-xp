import random, time
import pydirectinput as pdi

pdi.FAILSAFE = False
pdi.PAUSE = 0.0

DRY = False


def click(x, y):
    if DRY:
        return
    pdi.moveTo(int(x), int(y)); time.sleep(0.03)
    pdi.mouseDown(); time.sleep(0.04); pdi.mouseUp()


def move_rel(dx, dy):
    if DRY:
        return
    pdi.moveRel(int(round(dx)), int(round(dy)), _pause=False)


def tap(key, hold=0.08):
    if DRY:
        return
    pdi.keyDown(key); time.sleep(hold); pdi.keyUp(key)


def jiggle():
    """放置判定を避けるランダム入力"""
    if DRY:
        print("[dry] jiggle")
        return

    kind = random.random()
    if kind < 0.45:
        keys = random.sample(["w", "a", "s", "d"], k=random.randint(1, 2))
        for k in keys: pdi.keyDown(k)
        time.sleep(random.uniform(0.25, 0.7))
        for k in keys: pdi.keyUp(k)
    elif kind < 0.65:
        tap("space", 0.1)
    elif kind < 0.80:
        tap("c", 0.12)
    elif kind < 0.92:
        pdi.mouseDown(); time.sleep(random.uniform(0.1, 0.25)); pdi.mouseUp()
    else:
        tap("r", 0.06)
        move_rel(random.randint(-40, 40), random.randint(-15, 15))
