import math
import random

from lib.anim import run_frames, scale
from lib.palettes import WARM


def warm_twinkle(tree, stop_func, palette=WARM):
    """Every pixel slowly swells and fades on its own cycle, like fairy lights."""
    colours = [random.choice(palette.accents) for _ in tree]
    periods = [random.uniform(1.5, 4.0) for _ in tree]
    phases = [random.uniform(0, 2 * math.pi) for _ in tree]

    def step(t):
        for i, p in enumerate(tree):
            x = 0.5 + 0.5 * math.sin(2 * math.pi * t / periods[i] + phases[i])
            p.color = scale(colours[i], 0.06 + 0.94 * x * x)

    run_frames(tree, stop_func, step)
