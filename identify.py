"""
Helper for mapping out which pixel is where on the tree.

Stop the service first so the two don't fight over the SPI bus:
    sudo systemctl stop rgbtree.service

Usage:
    python3 identify.py          step through pixels 0-24 one at a time (Enter = next, b = back, q = quit)
    python3 identify.py 3 7 12   light just those pixels (white) until you press Enter
    python3 identify.py --arms   light the 8 arms in different colours, using the arm lists in lib/layout.py
    python3 identify.py --order  light one arm at a time in ARM_ORDER, round and round (Ctrl+C to stop).
                                 It should travel smoothly round the tree; if it jumps, reorder ARM_ORDER
                                 in lib/layout.py. Check the arm numbers printed to see which is which.
    python3 identify.py --tiers  light the top, middle and bottom LED of every arm in turn: checks that
                                 the arms really run top to bottom
"""
import sys
from time import sleep

from lib.layout import ARMS, ARM_ORDER, STAR, tier
from lib.tree import RGBXmasTree
ARM_COLOURS = [
    ("red", (1, 0, 0)),
    ("green", (0, 1, 0)),
    ("blue", (0, 0, 1)),
    ("yellow", (1, 1, 0)),
    ("cyan", (0, 1, 1)),
    ("magenta", (1, 0, 1)),
    ("orange", (1, 0.3, 0)),
    ("white", (1, 1, 1)),
]


def show(tree, colours):
    """colours: dict of pixel index -> (r, g, b). Everything else is off."""
    tree.updates_enabled = False
    for i, p in enumerate(tree):
        p.color = colours.get(i, (0, 0, 0))
    tree.apply()
    tree.updates_enabled = True


def show_order(tree):
    n = len(ARM_ORDER)
    while True:
        for pos, arm_index in enumerate(ARM_ORDER):
            arm = ARMS[arm_index]
            print("position %d of %d: arm %d (pixels %s)" % (pos + 1, n, arm_index, arm))
            show(tree, {p: ARM_COLOURS[pos % len(ARM_COLOURS)][1] for p in arm})
            sleep(3.0)


def show_tiers(tree):
    names = ["top", "middle", "bottom"]
    while True:
        for n, name in enumerate(names):
            print("%s LED of every arm (pixels %s)" % (name, tier(n)))
            show(tree, {p: (1, 1, 1) for p in tier(n)})
            sleep(3.0)


def step_through(tree):
    i = 0
    while True:
        show(tree, {i: (1, 1, 1)})
        answer = input("Pixel %d lit  [Enter=next, b=back, q=quit] " % i).strip().lower()
        if answer == "q":
            return
        if answer == "b":
            i = (i - 1) % len(tree)
        else:
            i = (i + 1) % len(tree)


def main(argv):
    tree = RGBXmasTree(brightness=0.25)
    try:
        if argv and argv[0] == "--arms":
            colours = {STAR: (1, 1, 1)}
            for arm, (name, rgb) in zip(ARMS, ARM_COLOURS):
                print("arm %s: pixels %s" % (name, arm))
                for pixel in arm:
                    colours[pixel] = rgb
            show(tree, colours)
            input("Top pixel (3) is white. Press Enter to finish. ")
        elif argv and argv[0] == "--order":
            show_order(tree)
        elif argv and argv[0] == "--tiers":
            show_tiers(tree)
        elif argv:
            show(tree, {int(a): (1, 1, 1) for a in argv})
            input("Pixels %s lit. Press Enter to finish. " % ", ".join(argv))
        else:
            step_through(tree)
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        tree.updates_enabled = True
        tree.off()
        tree.close()


if __name__ == "__main__":
    main(sys.argv[1:])
