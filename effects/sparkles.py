import random
from time import sleep

from lib.anim import running
from lib.fade import fade_to
from lib.palettes import ICE
from lib.tree import RGBXmasTree


def sparkles(tree: RGBXmasTree, stop_func, palette=ICE):
    """Steady background colour with random pixels flashing in the palette's accent colours."""
    main_colour = palette.base
    main_brightness = 0.033
    sparkle_brightness = 0.125
    sparkle_colours = palette.accents
    flash_time = 0.1

    tree.brightness = main_brightness
    fade_to(tree, main_colour)

    tree.updates_enabled = False
    while running(stop_func):
        # sleep for between 0.1 and 0.4 seconds
        sleep(random.randrange(1, 4, 1) / 10)
        # flash a random pixel
        p = random.choice(tree)
        p.color = random.choice(sparkle_colours)
        p.brightness = sparkle_brightness
        tree.apply()
        sleep(flash_time)
        p.color = main_colour
        p.brightness = main_brightness
        tree.apply()
