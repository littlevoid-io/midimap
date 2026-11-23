"""LEDs of the XL3: the brightness of a bound control follows its position, from `Ledmin<kind>` to the full color."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.drivers import lcxl3 as xl3
from mapper_helpers import lcxl3

CONTROLS = lcxl3()


def test_an_led_grows_from_its_floor_to_the_full_color_with_its_position() -> None:
    assert xl3.brightness(0.0, 0.15) == 0.15
    assert xl3.brightness(0.5, 0.15) == pytest.approx(0.575)
    assert xl3.brightness(1.0, 0.15) == 1.0
    assert xl3.brightness(None, 0.15) == 1.0
    assert xl3.brightness(0.0, 0.0) == 0.0
    encoder = State("k1", "Size", "0", 0.0, "ff8000", "")
    assert xl3.lit(encoder, 0.15) == (19, 10, 0)
    assert xl3.lit(encoder._replace(position=1.0), 0.15) == (127, 64, 0)
    assert xl3.lit(encoder._replace(color=None), 0.15) == (0, 0, 0)


def test_feedback_sends_an_led_when_its_color_changes_and_scales_it_by_the_floor() -> None:
    encoder = State("k1", "Size", "0.5", 0.5, "ff8000", "")
    held = State("b1", "Go", "", None, "ffffff", "")
    previous = {"k1": encoder, "b1": held}
    assert xl3.feedback(CONTROLS, previous, [encoder, held]) == []
    floors = {"encoder": 0.5, "button": 0.15}
    assert xl3.feedback(CONTROLS, {}, [encoder], floors)[0] == (*xl3.HEADER, *xl3.RGB, 13, 95, 48, 0, xl3.END)


def test_each_kind_has_its_own_floor_and_a_fader_has_no_led() -> None:
    encoder = State("k1", "Size", "0", 0.0, "ffffff", "")
    button = State("b1", "On", "Off", 0.0, "ffffff", "")
    fader = State("s1", "Level", "0", 0.0, "ffffff", "")
    floors = {"encoder": 0.1, "button": 0.4}
    leds = [message for message in xl3.feedback(CONTROLS, {}, [encoder, button, fader], floors)
            if message[len(xl3.HEADER):len(xl3.HEADER) + 2] == xl3.RGB]
    assert leds == [(*xl3.HEADER, *xl3.RGB, 13, 13, 13, 13, xl3.END), (*xl3.HEADER, *xl3.RGB, 37, 51, 51, 51, xl3.END)]
