import random

from colorzero import Hue

from lib.anim import mix, run_frames, scale
from lib.layout import STAR, tier
from lib.palettes import CYAN, GOLD, GREEN, MAGENTA, RED, WHITE


def burst(tree, stop_func, colours=(RED, GOLD, GREEN, CYAN, MAGENTA, WHITE), period=3.2):
    """A flash at the star spreads out ring by ring down the tree, then fades; repeat in a new colour."""
    order = list(colours)
    random.shuffle(order)
    rings = [tier(0), tier(1), tier(2)]

    def step(t):
        cycle, tc = int(t // period), t % period
        colour = order[cycle % len(order)]
        tree[STAR].color = scale(colour, max(0.1, 1.0 - tc / 0.7))
        for j, ring in enumerate(rings):
            x = tc - (0.25 + 0.3 * j)
            level = 0.0 if x < 0 else max(0.0, 1.0 - x / 1.0) ** 1.5
            ring_colour = colour + Hue(deg=25 * j)
            for pixel in ring:
                tree[pixel].color = scale(ring_colour, level)

    run_frames(tree, stop_func, step)
