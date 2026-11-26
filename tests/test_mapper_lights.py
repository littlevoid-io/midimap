"""The light of a binding on the panel (type, steps, index and origin) and the state cells that carry it."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import State
from littlelib.midi.mapper.core.lights import Light, light
from littlelib.midi.mapper.core.params import ACTION
from littlelib.midi.mapper.core.profile import parseProfile
from littlelib.midi.mapper.core.snapshot import snapshot, stateCells
from mapper_helpers import MAPPER, binding, table

PROFILE = parseProfile(table(MAPPER / "profiles" / "lcxl3.tsv"))


@pytest.mark.parametrize("style, mode, expected", [
    ("toggle", "toggle", Light("toggle", index=1)),
    ("float", "toggle", Light("toggle", index=1)),
    ("pulse", "pulse", Light("pulse", index=1)),
    ("momentary", "pulse", Light("momentary", index=1)),
    ("float", "pulse", Light("momentary", index=1)),
    (ACTION, ACTION, Light(ACTION)),
])
def test_a_button_mode_names_the_light(style: str, mode: str, expected: Light) -> None:
    assert light(binding("b1", mode=mode, stepped=True, style=style), 1.0) == expected


def test_a_menu_lights_its_item() -> None:
    menu = binding(low=0.0, high=3.0, stepped=True, options=("A", "B", "C", "D"), style="menu")
    assert light(menu, 2.0) == Light("menu", 4, 2)
    assert light(menu, 7.0) == Light("menu", 4, 3)


def test_an_int_counts_its_values_from_the_low_end() -> None:
    assert light(binding(low=1.0, high=8.0, stepped=True, style="int"), 4.0) == Light("int", 8, 3)
    assert light(binding(low=10.0, high=0.0, stepped=True, style="int"), 10.0) == Light("int", 11, 0)
    assert light(binding(low=0.0, high=1.0, stepped=True, style="toggle"), 1.0) == Light("int", 2, 1)


def test_a_float_across_zero_has_the_position_of_zero() -> None:
    assert light(binding(low=0.0, high=1.0), 0.5) == Light("float")
    assert light(binding(low=-1.0, high=1.0), 0.5).origin == pytest.approx(0.5)
    assert light(binding(low=-1.0, high=3.0), 0.5).origin == pytest.approx(0.25)
    assert light(binding(low=-1.0, high=1.0, curve="Quadratic.In"), 0.0).origin == pytest.approx(0.5 ** 0.5)


def test_state_cells_list_every_control_in_profile_order() -> None:
    states = [State("k2", "Size", "0.25", 0.5, "ff8000", "", "a:X", light=Light("int", 11, 2), curve="Cubic.In"),
              State("b1", "Go", "", None, "0050ff", "g", "a:Go", True, light=Light("pulse"))]
    cells = stateCells(PROFILE, states)
    assert [row[0] for row in cells[1:]] == [control.name for control in PROFILE]
    assert cells[1] == ["k1", "encoder", "1", "3", "1", "1", "", "", "", "0", *[""] * 18]
    assert cells[2][10:] == ["a:X", "Size", "0.25", "0.5000", "ff8000", "", "", "", "Cubic.In", "", "int", "11", "2",
                              "", "", "", "", ""]
    assert next(row for row in cells if row[0] == "b1")[10:] == ["a:Go", "Go", "", "", "0050ff", "g", "1", "", "", "", "pulse",
                                                                "", "", "", "", "", "", ""]
    assert next(row for row in cells if row[0] == "pageup")[4:10] == ["1", "1", "page", "Page", "chevron-up", "0"]
    assert next(row for row in cells if row[0] == "novation")[9] == "40"
    assert next(row for row in cells if row[0] == "mode")[:9] == ["mode", "fixed", "7", "1", "2", "1", "shift", "Mode", ""]
    controls = snapshot(cells, 1, 1, [], "", "", "edit", True)["controls"]
    assert (controls[1]["position"], controls[1]["steps"], controls[1]["index"], controls[0]["index"]) == (0.5, 11, 2, None)
    assert (controls[1]["curve"], controls[0]["curve"]) == ("Cubic.In", "")
    assert snapshot([], 1, 1, [], "ready", "", "edit", True)["controls"] == []


def test_state_cells_carry_the_physical_position_and_the_pickup() -> None:
    states = [State("s1", "Level", "0.5", 0.5, "ffffff", "", "a:L", light=Light("float"), physical=0.25, pickup=True),
              State("k1", "", "", None, None, "", physical=1.0)]
    cells = stateCells(PROFILE, states)
    rows = {row[0]: row for row in cells[1:]}
    assert (rows["s1"][-4:-2], rows["k1"][-4:-2], rows["k2"][-4:-2]) == (["0.2500", "1"], ["1.0000", ""], ["", ""])
    controls = {control["control"]: control for control in snapshot(cells, 1, 1, [], "", "", "edit", True)["controls"]}
    assert [(controls[name]["physical"], controls[name]["pickup"]) for name in ("s1", "k1", "k2")] == [
        (0.25, True), (1.0, False), (None, False)]


def test_state_cells_carry_the_preset_marks_of_any_control() -> None:
    states = [State("k1", "Size", "0.25", 0.5, "ffffff", "", "a:X", light=Light("float"))]
    cells = stateCells(PROFILE, states, {"k1"}, {"k2": "missing"})
    rows = {row[0]: row for row in cells[1:]}
    assert (rows["k1"][-2:], rows["k2"][-2:], rows["mode"][-2:]) == (["1", ""], ["", "missing"], ["", ""])
    controls = {control["control"]: control for control in snapshot(cells, 1, 1, [], "", "", "edit", True)["controls"]}
    assert [(controls[name]["changed"], controls[name]["warning"]) for name in ("k1", "k2")] == [
        (True, ""), (False, "missing")]
