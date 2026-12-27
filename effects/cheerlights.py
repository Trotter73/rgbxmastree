import math
import random
import threading
import urllib.request

from colorzero import Color

from lib.anim import mix, run_frames, scale
from lib.layout import STAR, tier

# The CheerLights colour is shared by lights all over the world. It is published on a public ThingSpeak
# channel (number 1417); field 2 holds the latest colour as a hex value such as "#FF0000".
URL = "https://api.thingspeak.com/channels/1417/field/2/last.txt"
POLL_SECONDS = 30      # be polite: the colour changes a few times an hour at most
TIMEOUT = 10           # seconds to wait for the server before giving up until the next poll
WAITING = Color(1.0, 0.62, 0.28)   # warm glow shown until the first colour arrives, or if the network is down


def fetch_colour():
    """Ask CheerLights for the current colour. Returns a Color, or None if it can't be read."""
    try:
        with urllib.request.urlopen(URL, timeout=TIMEOUT) as response:
            text = response.read(64).decode("ascii", "replace").strip()
        if len(text) == 7 and text[0] == "#":
            return Color(text)
    except Exception:
        pass
    return None


def cheerlights(tree, stop_func):
    """Shows the current CheerLights colour (chosen by people all over the world), sweeping down the tree when it changes."""
    lock = threading.Lock()
    latest = [None]
    done = threading.Event()

    def poll():
        while not done.is_set():
            colour = fetch_colour()
            if colour is not None:
                with lock:
                    latest[0] = colour
            done.wait(POLL_SECONDS)

    threading.Thread(target=poll, daemon=True).start()

    # Order the colour change arrives in: the star, then each level of the tree from the top down.
    delay = {STAR: 0.0}
    for level in range(3):
        for p in tier(level):
            delay[p] = 0.3 + 0.35 * level
    sweep = 0.7   # seconds each pixel takes to fade to the new colour

    target = WAITING
    from_colour = [WAITING] * len(tree)
    shown = [WAITING] * len(tree)
    changed_at = -10.0
    phases = [random.uniform(0, 2 * math.pi) for _ in tree]
    periods = [random.uniform(3.0, 6.0) for _ in tree]

    def step(t):
        nonlocal target, changed_at
        with lock:
            new = latest[0]
        if new is not None and tuple(new) != tuple(target):
            from_colour[:] = shown
            target, changed_at = new, t
        for i, p in enumerate(tree):
            k = (t - changed_at - delay.get(i, 0.0)) / sweep
            base = mix(from_colour[i], target, k)
            shown[i] = base
            # a slow, gentle shimmer so the tree looks alive even when the colour isn't changing
            shimmer = 0.88 + 0.12 * math.sin(2 * math.pi * t / periods[i] + phases[i])
            if target is WAITING:   # still waiting: breathe a little more
                shimmer = 0.6 + 0.4 * math.sin(2 * math.pi * t / 5.0 + phases[i] * 0.2) ** 2
            p.color = scale(base, shimmer)

    try:
        run_frames(tree, stop_func, step)
    finally:
        done.set()
