"""
Physical layout of the tree.

Pixel 3 is the star on top. The other 24 pixels form 8 "arms": one column of 3 LEDs
down each face of the two crossed boards, listed top to bottom. (Same arm lists
that streams.py and colour_waves.py always used.)

ARM_ORDER says which arms sit next to each other going round the tree. Effects that
sweep or spiral round the tree (beacon, candy cane, snowfall) use it. If a sweep
looks like it jumps around, run `python3 identify.py --order` and reorder this list
until it travels smoothly round the tree.
"""

STAR = 3

ARMS = [
    [2, 1, 0],
    [4, 5, 6],
    [9, 8, 7],
    [10, 11, 12],
    [13, 14, 15],
    [18, 17, 16],
    [21, 20, 19],
    [22, 23, 24],
]

# Indices into ARMS, in order round the tree. Adjust to match your tree.
ARM_ORDER = [5, 4, 1, 3, 7, 6, 2, 0]


def arms_in_order():
    """The 8 arms (each a list of 3 pixels, top to bottom) in order round the tree."""
    return [ARMS[i] for i in ARM_ORDER]


def tier(n):
    """Pixels at height n (0 = top of each arm, 2 = bottom), in round-the-tree order."""
    return [arm[n] for arm in arms_in_order()]
