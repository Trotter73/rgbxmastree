from statistics import mean

from colorzero import Color
from gpiozero import SPIDevice, SourceMixin
from gpiozero.pins.pigpio import PiGPIOFactory

def _gpio_number(pin):
    """gpiozero 2.x hands the pigpio software SPI pin names like 'GPIO12'; pigpio needs plain numbers."""
    return int(str(pin).replace("GPIO", ""))


class _PigpioFactory(PiGPIOFactory):
    """
    PiGPIOFactory that also works with gpiozero 2.x (the version in Debian 13), where the bit-banged
    SPI calls fail with "struct.error: required argument is not an integer". With gpiozero 1.6.x the
    pin numbers are already integers and this changes nothing.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        conn = self._connection
        for name, count in (("bb_spi_open", 4), ("bb_spi_close", 1), ("bb_spi_xfer", 1)):
            original = getattr(conn, name)

            def wrapper(*a, _original=original, _count=count):
                return _original(*[_gpio_number(x) for x in a[:_count]], *a[_count:])

            setattr(conn, name, wrapper)


max_brightness = 31

# Colour values are treated as "looks right on screen" values and converted to LED power
# with this gamma, which makes fades and dim colours look much smoother. Set to 1.0 for the
# old linear behaviour.
GAMMA = 2.2

# The LEDs have a coarse 5-bit global brightness and a fine 8-bit colour level. When True,
# apply() picks the lowest global brightness that can show the requested level and spends
# the 8-bit colour range on it, giving much smoother dimming than the 5-bit value alone.
# Set to False to send brightness_int exactly as before.
FINE_DIMMING = True


class Pixel:
    def __init__(self, parent, index, brightness=0.5):
        self.parent = parent
        self.index = index
        self._color = (0, 0, 0)
        self._brightness_int = int(brightness * max_brightness)

    @property
    def color(self):
        return Color(*self._color)

    @color.setter
    def color(self, c):
        r, g, b = c
        self._color = (r, g, b)
        self.parent.apply(False)

    @property
    def value(self):
        return self._color

    @value.setter
    def value(self, value):
        self.color = value

    @property
    def r(self):
        return self._color[0]

    @property
    def g(self):
        return self._color[1]

    @property
    def b(self):
        return self._color[2]

    @property
    def brightness(self):
        return self._brightness_int / max_brightness

    @brightness.setter
    def brightness(self, b):
        self.brightness_int = int(b * max_brightness)

    @property
    def brightness_int(self):
        return self._brightness_int

    @brightness_int.setter
    def brightness_int(self, b):
        self._brightness_int = b
        if self._brightness_int < 0:
            self._brightness_int = 0
        if self._brightness_int > max_brightness:
            self._brightness_int = max_brightness
        self.parent.apply(False)

    def on(self):
        self.color = (1, 1, 1)

    def off(self):
        self.color = (0, 0, 0)


class RGBXmasTree(SourceMixin, SPIDevice):
    def __init__(self, pixels=25, brightness=0.5, mosi_pin=12, clock_pin=25, *args, **kwargs):
        super(RGBXmasTree, self).__init__(mosi_pin=mosi_pin,
                                          clock_pin=clock_pin,
                                          pin_factory=_PigpioFactory(),
                                          *args,
                                          **kwargs)
        self._spi.rate = 250000
        self._all = [Pixel(parent=self, index=i, brightness=brightness) for i in range(pixels)]
        self.updates_enabled = True
        self._master = 1.0
        self.off()

    def __len__(self):
        return len(self._all)

    def __getitem__(self, index):
        return self._all[index]

    def __iter__(self):
        return iter(self._all)

    @property
    def value(self):
        return [p.value for p in self]

    @value.setter
    def value(self, value):
        was_enabled = self.updates_enabled
        self.updates_enabled = False
        for i in range(0, len(value)):
            self[i].value = value[i]
        self.updates_enabled = was_enabled
        self.apply(False)

    @property
    def color(self):
        average_r = mean(pixel.color[0] for pixel in self)
        average_g = mean(pixel.color[1] for pixel in self)
        average_b = mean(pixel.color[2] for pixel in self)
        return Color(average_r, average_g, average_b)

    @color.setter
    def color(self, c):
        was_enabled = self.updates_enabled
        self.updates_enabled = False
        for p in self:
            p.color = c
        self.updates_enabled = was_enabled
        self.apply(False)

    @property
    def brightness(self):
        return self.brightness_int / max_brightness

    @brightness.setter
    def brightness(self, brightness):
        self.brightness_int = int(brightness * max_brightness)

    @property
    def brightness_int(self):
        return int(mean(p.brightness_int for p in self))

    @brightness_int.setter
    def brightness_int(self, b):
        was_enabled = self.updates_enabled
        self.updates_enabled = False
        for p in self:
            p.brightness_int = b
        self.updates_enabled = was_enabled
        self.apply(False)

    @property
    def master(self):
        """Overall brightness multiplier on top of every pixel's own brightness (1.0 = unchanged)."""
        return self._master

    @master.setter
    def master(self, value):
        value = max(0.0, float(value))
        if abs(value - self._master) > 0.001:
            self._master = value
            self.apply(False)

    @staticmethod
    def _channel(c):
        return max(0.0, min(1.0, c)) ** GAMMA

    def _pixel_bytes(self, p):
        """[global brightness byte, B, G, R] for one pixel"""
        r, g, b = (self._channel(p.r), self._channel(p.g), self._channel(p.b))
        level = p.brightness_int / max_brightness * self._master  # 1.0 = full LED power
        if not FINE_DIMMING:
            glob = min(max_brightness, p.brightness_int)
            k = self._master * 255
            return [0b11100000 | glob, min(255, int(b * k)), min(255, int(g * k)), min(255, int(r * k))]
        peak = max(r, g, b) * level
        if peak <= 0:
            return [0b11100000, 0, 0, 0]
        glob = min(max_brightness, max(1, -int(-peak * max_brightness // 1)))  # ceil
        k = level * max_brightness / glob * 255
        return [0b11100000 | glob, min(255, int(b * k + 0.5)), min(255, int(g * k + 0.5)), min(255, int(r * k + 0.5))]

    def apply(self, force=True):
        if not (self.updates_enabled or force):
            return

        start_of_frame = [0] * 4
        end_of_frame = [0] * 5
        pixels = [self._pixel_bytes(p) for p in self]
        pixel_bytes = [i for p in pixels for i in p]
        data = start_of_frame + pixel_bytes + end_of_frame
        self._spi.transfer(data)

    def on(self):
        self.color = (1, 1, 1)

    def off(self):
        self.color = (0, 0, 0)

    def close(self):
        super(RGBXmasTree, self).close()


if __name__ == '__main__':
    tree = RGBXmasTree()
    try:
        tree.on()
    finally:
        tree.close()
