import math
import random

from colorzero import Color

from lib.anim import mix, run_frames, scale
from lib.layout import STAR, arms_in_order
from lib.palettes import WHITE


def snowfall(tree, stop_func, sky=Color(0, 0, 0.3), snow=Color(0.8, 0.9, 1.0)):
    """Snowflakes fall from the top down random arms. Dim blue background, white star."""
    arms = arms_in_order()
    flakes = []  # [arm index, start time, speed in LEDs per second]
    next_spawn = [0.0]

    def step(t):
        if t >= next_spawn[0] and len(flakes) < 6:
            flakes.append([random.randrange(len(arms)), t, random.uniform(2.0, 3.5)])
            next_spawn[0] = t + random.uniform(0.15, 0.5)
        flakes[:] = [f for f in flakes if (t - f[1]) * f[2] < 3.5]
        for k, arm in enumerate(arms):
            for j, pixel in enumerate(arm):
                level = 0.0
                for arm_idx, start, speed in flakes:
                    if arm_idx == k:
                        position = (t - start) * speed - 0.5  # flake enters just above the top LED
                        level = max(level, 1.0 - abs(position - j) / 0.9)
                tree[pixel].color = mix(sky, snow, level)
        tree[STAR].color = scale(WHITE, 0.35 + 0.15 * math.sin(2 * math.pi * t / 4.0))

    run_frames(tree, stop_func, step)
