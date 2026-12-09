import math

from lib.anim import mix, run_frames, scale
from lib.layout import STAR, arms_in_order
from lib.palettes import GOLD, GREEN_RED


def beacon(tree, stop_func, palette=GREEN_RED, speed=3.0, trail=3.0):
    """
    A bright spot sweeps round the tree arm by arm with a fading trail. Lower LEDs
    lag slightly behind upper ones so it swirls downward. Uses ARM_ORDER in lib/layout.py.
    """
    arms = arms_in_order()
    n = len(arms)
    base = scale(palette.base, 0.2)

    def step(t):
        pos = t * speed
        head = palette.accents[int(pos // n) % len(palette.accents)]
        for k, arm in enumerate(arms):
            for j, pixel in enumerate(arm):
                behind = (pos - 0.35 * j - k) % n  # how far behind the beacon this LED is, in arms
                level = max(0.0, 1.0 - behind / trail) ** 2
                tree[pixel].color = mix(base, head, level)
        tree[STAR].color = scale(GOLD, 0.65 + 0.35 * math.sin(2 * math.pi * t / 3.0))

    run_frames(tree, stop_func, step)
