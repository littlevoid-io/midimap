"""The lights of pulses on buttons (`core/flashes.py`), on the device in memory and its clock: lit while held or read
on, and at least `FLASH` seconds from when they came on or the host wrote them."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from edit_world import Desk
from littlelib.midi.mapper.core.events import Write
from littlelib.midi.mapper.core.flashes import FLASH
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.rows import Row

# The XL3 button `b1` (CC 37 on channel 1).
PRESS, RELEASE = (0xB0, 37, 127), (0xB0, 37, 0)


@pytest.fixture
def desk() -> Desk:
    """`b1` bound to the pulse `noise1:Fire`, `k1` to `noise1:Amp`."""
    desk = Desk([Row("b1", "noise1:Fire"), Row("k1", "noise1:Amp")], noise1={"Fire": 0.0, "Amp": 0.5})
    desk.registry.owners[0].pars["Fire"].shape = Param("", "Fire", "pulse")
    desk.bind()
    return desk


def position(desk: Desk, control: str) -> float:
    """The position of `control` in the state table of the last flush."""
    header, *rows = desk.host.cells
    row = next(row for row in rows if row[header.index("control")] == control)
    return float(row[header.index("position")])


def lit(desk: Desk) -> float:
    return position(desk, "b1")


def test_a_short_press_lights_the_button_for_the_flash(desk: Desk) -> None:
    assert lit(desk) == 0.0
    desk.host.receive(PRESS, desk.device.now())
    desk.host.receive(RELEASE, desk.device.now())
    assert lit(desk) == 1.0
    desk.device.advance(FLASH)
    assert lit(desk) == 0.0


def test_a_long_press_lights_the_button_until_it_is_let_go(desk: Desk) -> None:
    desk.host.receive(PRESS, desk.device.now())
    desk.device.advance(1.0)
    assert lit(desk) == 1.0
    desk.host.receive(RELEASE, desk.device.now())
    assert lit(desk) == 0.0


def test_a_pulse_read_on_lights_it_for_the_flash(desk: Desk) -> None:
    fire = desk.registry.owners[0].pars["Fire"]
    fire.value = 1.0
    desk.host.flush()
    fire.value = 0.0
    desk.host.flush()
    assert lit(desk) == 1.0
    desk.device.advance(FLASH)
    assert lit(desk) == 0.0


def test_a_write_of_the_host_lights_it_for_the_flash(desk: Desk) -> None:
    fire = desk.registry.owners[0].pars["Fire"]
    desk.host.apply([Write("noise1:Fire", 1.0)])
    fire.value = 0.0
    desk.host.flush()
    assert lit(desk) == 1.0
    desk.device.advance(FLASH)
    assert lit(desk) == 0.0


def test_a_flash_leaves_the_other_controls_alone(desk: Desk) -> None:
    desk.host.receive(PRESS, desk.device.now())
    assert (lit(desk), position(desk, "k1")) == (1.0, pytest.approx(0.5))
