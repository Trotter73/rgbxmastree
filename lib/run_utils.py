import random
import signal
import traceback
from time import time, sleep

from lib.tree import RGBXmasTree


def _raise_interrupt(signum, frame):
    raise KeyboardInterrupt


def install_signal_handlers():
    """Ctrl+C, `kill` and `systemctl stop` all end the program cleanly (the LEDs go off and the tree is closed)."""
    for name in ("SIGTERM", "SIGHUP"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), _raise_interrupt)


def _as_dict(effects):
    if isinstance(effects, dict):
        return dict(effects)
    return {getattr(f, "__name__", str(f)): f for f in effects}


def run_random(effects, min_time=60, max_time=90, schedule=None, opt_in=()):
    """
    Cycle through the effects at random (effects: {name: function}, or just a list of functions).

    With a Schedule the tree is only lit while schedule.is_active(), brightness follows the
    schedule (including the evening dimming), and effect choice and timing follow its settings.
    Changing a setting takes effect immediately.
    """
    effects = _as_dict(effects)
    if schedule is None:
        effects = {n: f for n, f in effects.items() if n not in opt_in}
    if len(effects) < 1:
        return
    if len(effects) == 1 and schedule is None:
        run_single(next(iter(effects.values())))
        return

    def active():
        return schedule is None or schedule.is_active()

    signal.signal(signal.SIGTERM, _raise_interrupt)  # stop cleanly on SIGTERM too
    tree = RGBXmasTree()
    next_level_update = 0.0

    def update_level():
        nonlocal next_level_update
        if schedule is not None and time() >= next_level_update:
            tree.master = schedule.master_level()
            next_level_update = time() + 1

    try:
        while True:
            if not active():
                tree.updates_enabled = True
                tree.off()
                if schedule:
                    schedule.now_playing = ""
                while not active():
                    sleep(1)

            version = schedule.version if schedule else 0
            names, pinned = schedule.pool(list(effects), opt_in) if schedule else (list(effects), False)
            names = list(names)
            if not pinned:
                random.shuffle(names)

            for name in names:
                if not active() or (schedule and schedule.version != version):
                    break
                tree.updates_enabled = True
                tree.brightness_int = 1
                print("Running " + name)
                if schedule:
                    schedule.now_playing = name
                    lo, hi = schedule.min_time, schedule.max_time
                    stop_time = float("inf") if pinned else time() + random.uniform(lo, hi)
                else:
                    stop_time = time() + random.randrange(min_time, max_time, 1)

                def stop():
                    update_level()
                    if time() >= stop_time or not active():
                        return True
                    return schedule is not None and schedule.version != version

                update_level()
                try:
                    effects[name](tree, stop)
                except KeyboardInterrupt:
                    raise
                except Exception:  # one broken effect shouldn't take the tree down
                    traceback.print_exc()
                    sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        tree.updates_enabled = True
        tree.off()
        tree.close()


def run_single(f, max_duration=0):
    tree = RGBXmasTree()
    try:
        tree.brightness_int = 1
        if max_duration > 0:
            end_time = time() + max_duration

            def stop_func():
                return time() >= end_time
        else:
            stop_func = None
        f(tree, stop_func)
    except KeyboardInterrupt:
        pass
    finally:
        tree.updates_enabled = True
        tree.off()
        tree.close()
