import math
import random
from datetime import date

from lib.anim import mix, run_frames, scale
from lib.layout import STAR, arms_in_order
from lib.palettes import GOLD, GREEN, RED, WHITE
from effects.traditional_tree import traditional_tree


def days_until_christmas(today=None):
    today = today or date.today()
    year = today.year - 1 if (today.month == 1 and today.day <= 6) else today.year
    return (date(year, 12, 25) - today).days


def countdown(tree, stop_func, today=None):
    """
    Advent-style countdown: the 24 arm LEDs stand for the days up to Christmas Day. One goes out
    each day (bottom ring first, working up), so the number still lit is the days left. On
    Christmas Day and for the twelve days after, the whole tree sparkles gold and white.
    Outside that window it shows the traditional tree.
    """
    days = days_until_christmas(today)
    arms = arms_in_order()

    if days > 24 or days < -12:
        return traditional_tree(tree, stop_func)

    if days <= 0:
        colours = [mix(GOLD, WHITE, random.random()) for _ in tree]
        periods = [random.uniform(0.8, 2.0) for _ in tree]
        phases = [random.uniform(0, 2 * math.pi) for _ in tree]

        def step(t):
            for i, p in enumerate(tree):
                x = 0.5 + 0.5 * math.sin(2 * math.pi * t / periods[i] + phases[i])
                p.color = scale(colours[i], 0.05 + 0.95 * x ** 6)
            tree[STAR].color = scale(GOLD, 0.8 + 0.2 * math.sin(2 * math.pi * t / 1.5))

        return run_frames(tree, stop_func, step)

    # bottom ring goes out first, then the middle, then the top
    sequence = [(k, j) for j in (2, 1, 0) for k in range(len(arms))]
    out = set(sequence[:24 - days])
    phases = {kj: random.uniform(0, 1) for kj in sequence}

    def step(t):
        for k, j in sequence:
            pixel = arms[k][j]
            if (k, j) in out:
                tree[pixel].color = (0, 0, 0)
            else:
                colour = RED if (k + j) % 2 == 0 else GREEN
                tree[pixel].color = scale(colour, 0.65 + 0.35 * math.sin(2 * math.pi * (t * 0.4 + phases[(k, j)])))
        tree[STAR].color = scale(GOLD, 0.65 + 0.35 * math.sin(2 * math.pi * t / 3.0))

    run_frames(tree, stop_func, step)
