import argparse
import sys
from functools import partial
from pathlib import Path

from colorzero import Color

from effects.beacon import beacon
from effects.brightness_waves2 import brightness_waves2
from effects.burst import burst
from effects.candy_cane import candy_cane
from effects.cheerlights import cheerlights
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
from lib.run_utils import install_signal_handlers, run_random, run_single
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
    "cheerlights": cheerlights,
}

# Effects that are only in the shuffle once switched on in the web page (they can always be picked with
# "Show: Only ..." or --effect). CheerLights needs the internet.
OPT_IN = {"cheerlights"}

DEFAULT_SETTINGS = Path(__file__).with_name("schedule.json")


def _summary(effect):
    doc = (getattr(effect, "func", effect).__doc__ or "").strip().splitlines()
    return doc[0] if doc else ""


def main(argv=None):
    parser = argparse.ArgumentParser(description="RGB Xmas Tree")
    parser.add_argument("--list", action="store_true", help="list the effects and exit")
    parser.add_argument("--effect", metavar="NAME", help="run just this effect (no schedule, no web page)")
    parser.add_argument("--port", type=int, default=8080, help="web page port (default 8080)")
    parser.add_argument("--no-web", action="store_true", help="don't start the web page")
    parser.add_argument("--settings", type=Path, default=DEFAULT_SETTINGS, help="settings file (default schedule.json)")
    args = parser.parse_args(argv)

    if args.list:
        for name, effect in EFFECTS.items():
            print("%-22s %s" % (name, _summary(effect)))
        return 0

    if args.effect and args.effect not in EFFECTS:
        print("No effect called %r. Try: python3 main.py --list" % args.effect, file=sys.stderr)
        return 2

    install_signal_handlers()
    server = None
    try:
        if args.effect:
            run_single(EFFECTS[args.effect])
        else:
            schedule = Schedule(args.settings)
            if not args.no_web:
                try:
                    server = start_web_server(schedule, effect_names=EFFECTS.keys(), port=args.port, opt_in=OPT_IN)
                    print("Web page on port %d" % args.port, flush=True)
                except OSError as e:
                    print("Web page not started (port %d: %s)" % (args.port, e), file=sys.stderr)
            run_random(EFFECTS, schedule=schedule, opt_in=OPT_IN)
    except OSError as e:
        print("Could not set up the tree (is pigpiod running? try: sudo systemctl start pigpiod): %s" % e,
              file=sys.stderr)
        return 1
    finally:
        if server:
            server.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
