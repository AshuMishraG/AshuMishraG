"""The second picture: what I build with, next to the last 52 weeks. On a phone one is above the other."""
import ring
import stack
from core import SKY_CSS, frame, sky


def build(days, profile, phone=False):
    if phone:
        w, h = 640, 980
        parts = [stack.layer(profile, 320, 232, 258, 200, 26), ring.layer(days, 320, 712, 262, 46)]
    else:
        w, h = 1280, 424
        parts = [stack.layer(profile, 306, 212, 266, 182, 26), ring.layer(days, 962, 216, 262, 38)]
    title, css, defs, body = (list(x) for x in zip(*parts))
    return frame(w, h, ". ".join(title), SKY_CSS + "".join(css), "".join(defs), sky(w, h, 23, 300 if phone else 360) + "".join(body))
