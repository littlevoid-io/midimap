"""DJ TechTools Midi Fighter Twister driver, factory settings, bank 1: the RGB segment of each encoder in the colour of
its binding, at the brightness of its level; the ring at the host's position. Name, ports, bank select: `driver.tsv`;
protocol and marks: `notes.md`."""
from __future__ import annotations

import colorsys

from midimap.core.profile import Control
from midimap.core.values import nearest
from midimap.drivers.driver import Driver
from midimap.drivers.midi import FULL, Color, Message

# Ring position: the encoder's CC on channel 1; RGB colour: channel 2; RGB animation and brightness: channel 3.
RING, COLOR, ANIMATION = 0xB0, 0xB1, 0xB2
# Colour 0: the inactive colour (no override); 127: the active colour; 1-125: the Classic hue scale.
INACTIVE, ACTIVE = 0, 127
# The Classic scale runs from blue (value 1, hue 240 degrees) through cyan, green, yellow, red, magenta back to blue.
BLUE, SCALE = 240.0, 125
# Below this saturation a colour has no hue on the scale: white and greys show the active colour.
GREY = 0.25
# RGB brightness: animation 17 (0, off) to 47 (30, full); animation 0: none, the device's own brightness.
DARK, LEVELS, NONE = 17, 30, 0
ENCODERS = 16
# Brightness at level 0: half of the brightness scale ("15 - Mid" in the guide).
LED_MIN = 0.5


def hue(color: Color) -> int:
    """The colour value of `color` (7-bit RGB): its hue on the Classic scale, the active colour for a grey."""
    shade, saturation, _ = colorsys.rgb_to_hsv(*(channel / FULL for channel in color))
    if saturation < GREY:
        return ACTIVE
    return 1 + nearest((BLUE - shade * 360) % 360 / 360 * (SCALE - 1))


class Twister(Driver):
    FLOORS = dict.fromkeys(["encoder"], LED_MIN)

    def disconnect(self) -> list[Message]:
        """Every RGB segment back to its own colours and brightness."""
        return [message for index in range(ENCODERS) for message in ((COLOR, index, INACTIVE), (ANIMATION, index, NONE))]

    def light(self, control: Control, index: int, color: Color) -> list[Message]:
        """The colour, then its brightness: the brightest channel of `color` on the 30 steps."""
        return [(COLOR, index, hue(color)), (ANIMATION, index, DARK + nearest(max(color) / FULL * LEVELS))]

    def position(self, control: Control, value: float) -> list[Message]:
        """Sets the value and ring of an encoder; the device ignores it while the encoder turns."""
        return [] if control.index is None else [(RING, control.index, nearest(value * FULL))]
