from functools import partial
from pathlib import Path

from colorzero import Color

from effects.beacon import beacon
from effects.brightness_waves2 import brightness_waves2
from effects.burst import burst
from effects.candy_cane import candy_cane
from effects.colour_cycle import colour_cycle
from effects.colour_flashers import colour_flashers
from effects.colour_streams import colour_streams
from effects.colour_swap import colour_swap
from effects.colour_waves import colour_waves, colour_waves_vertical
from effects.countdown import countdown
from effects.random_colours import random_colours
from effects.random_sparkles import random_sparkles
from effects.snowfall import snowfall
from effects.sparkles import sparkles
from effects.streams import streams
from effects.traditional_tree import traditional_tree
from effects.warm_twinkle import warm_twinkle
from lib.palettes import GREEN_RED, ICE, RED_GOLD, WARM
from lib.run_utils import run_random
from lib.schedule import Schedule
from lib.web import start_web_server

# name -> effect. The names show up in the web page and in schedule.json.
EFFECTS = {
    # the originals
    "brightness_waves2": brightness_waves2,
    "colour_cycle": colour_cycle,
    "colour_flashers": colour_flashers,
    "colour_streams": colour_streams,
    "colour_swap": colour_swap,
    "colour_waves": colour_waves,
    "colour_waves_vertical": colour_waves_vertical,
    "random_colours": random_colours,
    "random_sparkles": random_sparkles,
    "sparkles_ice": partial(sparkles, palette=ICE),
    "streams_ice": partial(streams, palette=ICE),
    # the same effects in Christmas colours
    "sparkles_red_gold": partial(sparkles, palette=RED_GOLD),
    "sparkles_green_red": partial(sparkles, palette=GREEN_RED),
    "streams_red_gold": partial(streams, palette=RED_GOLD),
    "streams_green_red": partial(streams, palette=GREEN_RED),
    # new
    "traditional_tree": traditional_tree,
    "warm_twinkle": warm_twinkle,
    "beacon_green_red": partial(beacon, palette=GREEN_RED),
    "beacon_red_gold": partial(beacon, palette=RED_GOLD),
    "candy_cane": candy_cane,
    "candy_cane_red_green": partial(candy_cane, colours=(Color(1, 0, 0), Color(0, 1, 0))),
    "snowfall": snowfall,
    "burst": burst,
    "countdown": countdown,
}

if __name__ == '__main__':
    schedule = Schedule(Path(__file__).with_name('schedule.json'))
    start_web_server(schedule, effect_names=EFFECTS.keys(), port=8080)
    run_random(EFFECTS, schedule=schedule)
