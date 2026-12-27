# rgbxmastree

Some fun effects to use with the [3D RGB Xmas Tree for Raspberry Pi](https://thepihut.com/products/3d-rgb-xmas-tree-for-raspberry-pi).

I would recommend getting familiar with the [official examples](https://github.com/ThePiHut/rgbxmastree/tree/master/examples) before attempting to modify these.

## Getting Started

This has been tested on a Raspberry Pi 4 and ZeroW but it should be compatible with any model.

Make sure you have the required packages installed:

#### Raspberry Pi OS 12 & 13 (bookworm & trixie):
```bash
sudo apt install python3-gpiozero python3-pigpio pigpio
```

Start pigpiod:
```bash
sudo systemctl start pigpiod
sudo systemctl enable pigpiod # if you want to start pigpiod on boot
```
Run the main script:
```bash
python3 main.py
```
The `main.py` script cycles through the effects, choosing another effect at random every 60-90 seconds (adjustable, see below). It also starts a small web page for controlling the tree.

Some other ways to run it:

```bash
python3 main.py --list              # list the effects
python3 main.py --effect snowfall   # run just one effect until Ctrl+C (no schedule, no web page)
python3 main.py --no-web            # no web page
python3 main.py --port 8000         # web page on another port
```
Press Ctrl+C (or stop the service) to shut down: the tree is switched off and closed properly.

## Notes
Most of this code was based on the examples found here https://github.com/ThePiHut/rgbxmastree/.

While working with the RGB Xmas Tree I have made a couple of observations that could be helpful to others:
* You must be sure to exit the example scripts cleanly with Ctrl+C or SIGINT, otherwise they will not close the tree object properly which can sometimes cause the tree to stop functioning correctly. The only solution to this seems to be to power cycle the Raspberry Pi.
* The LEDs are controlled through quite a slow SPI interface. This has two drawbacks:
  * Each time a single LED is changed the state for all LEDs must be sent to the tree
  * Updating the tree state takes a noticeable amount of time so it is best to keep updates to a minimum to ensure smooth effects

Overriding the pin factory to use the pigpio driver makes a huge improvement to the speed of the SPI interface, especially on the Pi Zero.
In my tests this improved the update time from 0.2 seonds to 0.01 seconds.

The `tree.py` module in this repository is heavily modified from the official version to provide some enhancements:
* The brightness can be set for individual pixels
* Updates can be disabled, allowing you to configure the pixel values then apply the changes all at once. To use this set `tree.updates_enabled = False` then call `tree.apply()` to update the state of the LEDs.
* Uses the `pigpio` SPI driver instead of the default (`rpigpio` I think) to improve update time.
* Works with gpiozero 1.6 and 2.x. gpiozero 2.x passes pin names such as `GPIO12` to pigpio's bit-banged SPI, which fails, so `_PigpioFactory` in `lib/tree.py` converts them to numbers. You no longer need to pin an old gpiozero version.

## Starting at boot

Run the installer from the folder you cloned, as your normal user (it uses `sudo` itself):

```bash
./install-service.sh
```

It fills in your username and the folder path in `rgbxmastree.service`, installs it as a systemd service and starts it, so it
also runs at every boot. Nothing else needs editing. The user must be in the `gpio` group (the default Raspberry Pi OS
user is).

Check on it with `systemctl status rgbxmastree` or `journalctl -u rgbxmastree -f`, restart it with `sudo systemctl restart rgbxmastree`
and stop it with `sudo systemctl stop rgbxmastree` (the LEDs go off and the pins are released).

If you already start it another way (a crontab `@reboot` line, `rc.local`, or a service you set up by hand), remove that
first so two copies don't fight over the pins. The installer stops with a message if it finds another service that runs
the same `main.py`.

The service needs `pigpiod` (the tree always uses pigpio), and the service file makes systemd start it first. If you set the tree up earlier under another service name (for example `rgbtree.service`), disable that one first: `sudo systemctl disable --now rgbtree.service`.

To install it by hand instead, edit `User=`, `WorkingDirectory=` and `ExecStart=` in `rgbxmastree.service`, copy it to
`/etc/systemd/system/`, then run `sudo systemctl daemon-reload` and `sudo systemctl enable --now rgbxmastree`.

## The web page

`main.py` serves a page on port 8080: `http://<pi-address>:8080/`. There is no password, so keep it on your home network.

* **When:** follow up to four active periods a day (default 09:00 to 22:30, local time; a period can span midnight), or force the tree always on or always off. Settings saved by an older version, with a single start and end time, are converted automatically
* **Brightness:** an overall level (up to 400% of the tree's normal level, since the LEDs are quite dim), plus optional gradual dimming over the last N minutes of each period
* **Effects:** choose which effects are in the shuffle, show just one, set how long each runs, or skip to the next. `cheerlights` starts unticked (see below); tick it to add it to the shuffle
* The current state is also available as JSON at `/api/status`

Changes take effect immediately and are saved in `schedule.json` next to `main.py` (not tracked by git). The same settings
can be changed from Python via `Schedule.update()` in `lib/schedule.py`.

## Effects

Effects are registered by name in the `EFFECTS` dictionary in `main.py`. Several are one effect used with different palettes
(`lib/palettes.py`), so adding a variant is one line.

| Effect | What it does |
| --- | --- |
| `brightness_waves2`, `colour_cycle`, `colour_flashers`, `colour_streams`, `colour_swap`, `colour_waves`, `colour_waves_vertical`, `random_colours`, `random_sparkles` | The original effects |
| `sparkles_*`, `streams_*` | Random sparkles / streams of light down the arms, in ice, red/gold or green/red palettes |
| `traditional_tree` | Green tree, pulsing gold star, baubles that fade in and out |
| `warm_twinkle` | Every pixel swells and fades on its own cycle, like fairy lights |
| `beacon_green_red`, `beacon_red_gold` | A bright spot sweeps round the tree with a fading trail |
| `candy_cane`, `candy_cane_red_green` | Diagonal stripes spiralling round and down the tree |
| `snowfall` | Snowflakes fall from the top down random arms |
| `burst` | A flash at the star spreads outward ring by ring, then fades |
| `countdown` | Advent-style: the 24 arm LEDs are the days to Christmas, one goes out each day. Sparkles gold and white from Christmas Day for twelve days; otherwise shows the traditional tree |

### CheerLights

`cheerlights` shows the colour set by [CheerLights](https://cheerlights.com/), which people around the world can change, so the tree
matches every other CheerLights light. When the colour changes it sweeps down the tree from the star. The Pi needs internet access.

* The colour is read every 30 seconds from the public ThingSpeak channel the project publishes on (`URL` in `effects/cheerlights.py`). Nothing to install and no account or key needed
* If the network is down it keeps the last colour; before the first colour arrives it shows a gentle warm glow
* Because it needs the internet it is **not** in the shuffle until you tick it on the web page. You can always run it on its own: pick "Only: cheerlights" on the page, or `python3 main.py --effect cheerlights`

### Writing an effect

An effect is a function `effect(tree, stop_func)` that runs until `stop_func()` returns true (or forever if `stop_func` is
`None`). For animations, `lib/anim.py` has `run_frames(tree, stop_func, step)`, which calls your `step(elapsed_seconds)`
about 30 times a second, sends the whole frame to the tree in one update, and blends in from the previous effect.
`mix()` and `scale()` blend and dim colours.

## Tree layout

Pixel 3 is the star on top. The other 24 pixels are 8 "arms": a column of 3 LEDs down each face of the two crossed boards,
listed top to bottom in `lib/layout.py`. `ARM_ORDER` in the same file gives the order of the arms going round the tree, which
the effects that sweep or spiral (beacon, candy cane, snowfall) rely on. The values in this repository run clockwise when
viewed from above; reverse the list for the opposite direction.

`identify.py` helps you check a tree (stop the service first so two programs aren't driving it):

```bash
python3 identify.py          # step through pixels 0-24 one at a time
python3 identify.py 3 7      # light just those pixels
python3 identify.py --arms   # the 8 arms in different colours (star white)
python3 identify.py --order  # one arm at a time in ARM_ORDER, should travel smoothly round the tree
python3 identify.py --tiers  # top, middle and bottom LED of every arm in turn
```

## Brightness and colour handling

`lib/tree.py` applies a gamma curve (`GAMMA`) so fades and dim colours look smoother, and spreads dimming across the LEDs'
5-bit global and 8-bit colour brightness controls (`FINE_DIMMING`). Set `GAMMA = 1.0` and `FINE_DIMMING = False` there for the
old behaviour. The tree's `master` property scales the brightness of everything at once; the schedule uses it for the
brightness setting and evening dimming.
