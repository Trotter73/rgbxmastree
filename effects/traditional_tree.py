import math
import random

from lib.anim import mix, run_frames, scale
from lib.layout import ARMS, STAR
from lib.palettes import DEEP_GREEN, GOLD, RED, WHITE, BLUE, MAGENTA


def traditional_tree(tree, stop_func, leaf=DEEP_GREEN, baubles=(RED, GOLD, WHITE, BLUE, MAGENTA)):
    """Green tree, a gold star that gently pulses, and baubles that fade in and out."""
    pixels = [p for arm in ARMS for p in arm]
    active = {}  # pixel -> (start time, duration, colour)
    next_spawn = [0.5]

    def step(t):
        if t >= next_spawn[0] and len(active) < 5:
            free = [p for p in pixels if p not in active]
            active[random.choice(free)] = (t, random.uniform(2.5, 5.0), random.choice(baubles))
            next_spawn[0] = t + random.uniform(0.4, 1.4)
        for p in pixels:
            colour = leaf
            if p in active:
                start, dur, bauble = active[p]
                x = (t - start) / dur
                if x >= 1:
                    del active[p]
                else:
                    colour = mix(leaf, bauble, math.sin(math.pi * x) ** 1.5)
            tree[p].color = colour
        tree[STAR].color = scale(GOLD, 0.65 + 0.35 * math.sin(2 * math.pi * t / 3.0))

    run_frames(tree, stop_func, step)
