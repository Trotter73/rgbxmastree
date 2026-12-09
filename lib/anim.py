from time import time

from colorzero import Color

from lib.sleeper import Sleeper


def running(stop_func):
    return stop_func is None or not stop_func()


def mix(c1, c2, t):
    """Blend from colour c1 to c2 (t = 0..1)."""
    t = max(0.0, min(1.0, t))
    return Color(c1[0] + (c2[0] - c1[0]) * t,
                 c1[1] + (c2[1] - c1[1]) * t,
                 c1[2] + (c2[2] - c1[2]) * t)


def scale(c, k):
    """Dim (k < 1) a colour."""
    k = max(0.0, k)
    return Color(min(1.0, c[0] * k), min(1.0, c[1] * k), min(1.0, c[2] * k))


def run_frames(tree, stop_func, step, fps=30, fade_in=1.0):
    """
    Call step(elapsed_seconds) about `fps` times a second until stopped. step sets pixel
    colours; all changes are sent to the tree in one go after each call. For the first
    `fade_in` seconds the result is blended in from whatever the tree was showing before.
    """
    was_enabled = tree.updates_enabled
    tree.updates_enabled = False
    start = time()
    before = [p.color for p in tree]
    s = Sleeper()
    try:
        while running(stop_func):
            t = time() - start
            step(t)
            if t < fade_in:
                for p, c in zip(tree, before):
                    p.color = mix(c, p.color, t / fade_in)
            tree.apply()
            s.sleep(1.0 / fps)
    finally:
        tree.updates_enabled = was_enabled
