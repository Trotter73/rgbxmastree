import random
from time import sleep

from lib.anim import running
from lib.fade import fade_to
from lib.layout import ARMS, STAR
from lib.palettes import ICE
from lib.sleeper import Sleeper


def streams(tree, stop_func, palette=ICE):
    """Streams of light running down random arms from the star."""
    main_colour = palette.base
    stream_colour = palette.stream

    stream_pixels = [[STAR] + arm for arm in ARMS]

    fade_to(tree, main_colour)

    while running(stop_func):
        # sleep for between 0.5 and 1.2 seconds
        sleep(random.randrange(5, 12, 1) / 10)

        stream = random.choice(stream_pixels)
        s = Sleeper()
        for i in stream:
            tree[i].color = stream_colour
            s.sleep(0.05)
        s.sleep(0.1)
        for i in stream:
            tree[i].color = main_colour
            s.sleep(0.05)
