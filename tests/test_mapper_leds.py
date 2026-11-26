"""The LED of a control by the light of its first binding (`core/lights.py` `level`), on an encoder as on a button: a
switch off or on by its value, a step at `index / (steps - 1)`, a float at its position; and what the XL3 sends."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from edit_world import Desk
from littlelib.midi.mapper.core.flashes import FLASH
from littlelib.midi.mapper.core.lights import level
from littlelib.midi.mapper.core.params import Binding, Param
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.drivers.lcxl3 import LED_MIN, lit
from mapper_helpers import Host, binding

# The encoder `k1` of the XL3 at 100 of 127: above the middle.
HIGH = 100 / 127


@pytest.mark.parametrize("mode, style, value, expected", [
    ("toggle", "toggle", 1.0, 1.0),
    ("toggle", "toggle", 0.0, 0.0),
    ("toggle", "float", 0.75, 1.0),
    ("pulse", "momentary", 1.0, 1.0),
    ("pulse", "momentary", 0.0, 0.0),
    ("pulse", "pulse", 0.0, 0.0),
])
def test_a_switch_on_an_encoder_is_off_or_on_by_its_value(mode: str, style: str, value: float, expected: float) -> None:
    host = Host([binding("k1", "a:X", mode, stepped=True, style=style)], X=value)
    assert level(host.state("k1")) == expected


def test_a_pulse_on_an_encoder_above_its_middle_is_off() -> None:
    host = Host([binding("k1", "a:X", "pulse", stepped=True, style="pulse")], X=0.0)
    host.send("k1", HIGH)
    host.values["a:X"] = 0.0
    state = host.state("k1")
    assert (level(state), state.position) == (0.0, pytest.approx(HIGH))


@pytest.mark.parametrize("bound, value, expected", [
    (binding(low=0.0, high=3.0, stepped=True, options=("A", "B", "C", "D"), style="menu"), 2.0, 2 / 3),
    (binding(low=0.0, high=10.0, stepped=True, style="int"), 5.4, 0.5),
    (binding(low=2.0, high=4.0, stepped=True, style="int"), 4.0, 1.0),
    (binding(low=0.0, high=10.0, style="float"), 2.5, 0.25),
])
def test_a_step_lights_at_its_index_and_a_float_at_its_position(bound: Binding, value: float, expected: float) -> None:
    host = Host([bound], X=value)
    assert level(host.state("k1")) == pytest.approx(expected)


def test_the_xl3_lights_a_step_between_the_floor_and_full() -> None:
    menu = binding(low=0.0, high=3.0, stepped=True, options=("A", "B", "C", "D"), style="menu", color="ffffff")
    state = Host([menu], X=1.0).state("k1")
    shade = round(127 * (LED_MIN + (1 - LED_MIN) / 3))
    assert lit(state, LED_MIN) == (shade, shade, shade)


def test_a_pulse_on_an_encoder_flashes_when_it_crosses_its_middle() -> None:
    desk = Desk([Row("k1", "noise1:Fire")], noise1={"Fire": 0.0})
    desk.registry.owners[0].pars["Fire"].shape = Param("", "Fire", "pulse")
    desk.bind()
    desk.host.receive((0xBF, 13, 100), desk.device.now())
    assert index(desk) == "1"
    desk.device.advance(FLASH)
    assert index(desk) == "0"


def index(desk: Desk) -> str:
    """The light index of `k1` in the state table of the last flush."""
    header, *rows = desk.host.cells
    row = next(row for row in rows if row[header.index("control")] == "k1")
    return row[header.index("index")]


def test_a_menu_on_an_encoder_lights_its_step_up_and_down() -> None:
    """One detent at a time, up then down: floor, middle, full and back, the light of the value written each time."""
    menu = binding(low=0.0, high=2.0, stepped=True, options=("sine", "square", "saw"), style="menu")
    host = Host([menu], X=0.0)
    seen: list[tuple[str, int | None, float | None]] = []
    for detent in [*range(128), *range(127, -1, -1)]:
        host.send("k1", detent / 127)
        state = host.state("k1")
        step = (state.text, None if state.light is None else state.light.index, level(state))
        if not seen or seen[-1] != step:
            seen.append(step)
    assert seen == [("sine", 0, 0.0), ("square", 1, 0.5), ("saw", 2, 1.0), ("square", 1, 0.5), ("sine", 0, 0.0)]
