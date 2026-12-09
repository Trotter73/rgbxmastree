import math

from lib.anim import mix, run_frames, scale
from lib.layout import STAR, arms_in_order
from lib.palettes import GOLD, RED, WHITE


def candy_cane(tree, stop_func, colours=(RED, WHITE), speed=1.5):
    """Diagonal stripes that spiral round and down the tree. Uses ARM_ORDER in lib/layout.py."""
    arms = arms_in_order()
    a, b = colours[0], scale(colours[1], 0.7)  # white is much brighter than red, so tone it down

    def step(t):
        for k, arm in enumerate(arms):
            for j, pixel in enumerate(arm):
                u = (k + 2 * j - t * speed) % 4  # stripe pattern repeats every 4 arms
                s = 0.5 + 0.5 * math.cos(2 * math.pi * u / 4)
                tree[pixel].color = mix(b, a, s * s * (3 - 2 * s))  # smoothstep
        tree[STAR].color = scale(GOLD, 0.65 + 0.35 * math.sin(2 * math.pi * t / 3.0))

    run_frames(tree, stop_func, step)
