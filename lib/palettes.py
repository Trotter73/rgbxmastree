from collections import namedtuple

from colorzero import Color

# base: steady background colour. accents: colours used for sparkles, flashes, beacons etc.
# stream: colour of the streams that run down the arms
Palette = namedtuple("Palette", "name base accents stream")

RED = Color(1, 0, 0)
GREEN = Color(0, 1, 0)
BLUE = Color(0, 0, 1)
CYAN = Color(0, 1, 1)
MAGENTA = Color(1, 0, 1)
WHITE = Color(1, 1, 1)
GOLD = Color(1, 0.7, 0.05)
WARM_WHITE = Color(1, 0.65, 0.3)
DEEP_GREEN = Color(0, 0.55, 0)

# The original look of sparkles.py / streams.py
ICE = Palette("ice", BLUE, (BLUE, CYAN, WHITE), WHITE)
RED_GOLD = Palette("red_gold", RED, (GOLD, WHITE, GOLD), GOLD)
GREEN_RED = Palette("green_red", DEEP_GREEN, (RED, WHITE, GOLD), WHITE)
WARM = Palette("warm", Color(0.35, 0.12, 0), (WARM_WHITE, GOLD, WARM_WHITE), WARM_WHITE)
