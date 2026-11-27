"""midimap value math, pages and layers. The vectors (`midimap/spec/vectors`) are shared with the web port."""
from __future__ import annotations

from typing import Any

import pytest  # type: ignore[import-not-found]

from midimap.core.automap import Group
from midimap.core.easing import EASINGS
from midimap.core.pages import (
    bindings,
    layered,
    missing,
    onPage,
    pageCount,
    shown,
)
from midimap.core.params import ACTION, Param, action, resolve
from midimap.core.rows import Row
from midimap.core.values import (
    held,
    isOn,
    nearest,
    toPosition,
    toValue,
    valueText,
)

from .helpers import binding, lcxl3, vectors

# Curves that leave 0..1 or go back: a value has several positions.
OVERSHOOT = ("Back", "Elastic", "Bounce")
MONOTONIC = [name for name in EASINGS if not name.startswith(OVERSHOOT)]
PARAMS = {
    "a:X": Param("a:X", "X", "float", -1.0, 1.0, group="Shape"),
    "a:On": Param("a:On", "Enable", "toggle"),
    "a:Shape": Param("a:Shape", "Shape", "menu", 0.0, 2.0, ("Sine", "Saw", "Square")),
}


@pytest.mark.parametrize("case", vectors("values"))
def test_positions_map_to_values(case: dict[str, Any]) -> None:
    bound = binding(low=case["low"], high=case["high"], curve=case["curve"], stepped=case["stepped"])
    assert toValue(case["position"], bound) == pytest.approx(case["value"])


def test_the_curve_vectors_sample_every_easing() -> None:
    cases = vectors("curves")
    assert [case["curve"] for case in cases] == list(EASINGS)
    for case in cases:
        steps = len(case["values"]) - 1
        expected = [EASINGS[case["curve"]](step / steps) for step in range(steps + 1)]
        assert case["values"] == pytest.approx(expected, abs=1e-6), case["curve"]


@pytest.mark.parametrize("case", vectors("texts"))
def test_values_format_as_text(case: dict[str, Any]) -> None:
    bound = binding(mode=case["mode"], low=case["low"], high=case["high"], stepped=case["stepped"],
                    options=tuple(case["options"]))
    assert valueText(case["value"], bound) == case["text"]


@pytest.mark.parametrize("curve", MONOTONIC)
def test_values_map_back_to_positions(curve: str) -> None:
    bound = binding(low=0.1, high=0.6, curve=curve)
    for step in range(11):
        position = step / 10
        assert toPosition(toValue(position, bound), bound) == pytest.approx(position, abs=2e-3)


def test_a_linear_value_over_the_unit_range_is_its_own_position() -> None:
    values = [step / 1000 for step in range(1001)]
    assert [toPosition(value, binding()) for value in values] == values


@pytest.mark.parametrize("curve", MONOTONIC)
@pytest.mark.parametrize(("low", "high"), [(0.0, 1.0), (0.1, 0.6), (5.0, -3.0)])
def test_a_value_maps_back_to_a_position_of_the_same_value(curve: str, low: float, high: float) -> None:
    bound = binding(low=low, high=high, curve=curve)
    values = [toValue(step / 100, bound) for step in range(101)]
    assert [toValue(toPosition(value, bound), bound) for value in values] == values


def test_rounding_is_half_up() -> None:
    assert [nearest(value) for value in (0.5, 1.5, 2.5, -0.5, 2.4)] == [1, 2, 3, 0, 2]


def test_held_position_survives_inside_a_step() -> None:
    steps = binding(low=0.0, high=3.0, stepped=True)
    assert held(0.1, 0.0, steps) == 0.1
    assert held(0.1, 2.0, steps) == pytest.approx(2 / 3, abs=1e-5)
    assert held(None, 3.0, steps) == pytest.approx(1.0, abs=1e-5)


def test_inverted_range_and_switch_state() -> None:
    inverted = binding(low=1.0, high=0.0)
    assert toPosition(0.75, inverted) == pytest.approx(0.25, abs=1e-5)
    assert isOn(0.9, binding()) and not isOn(0.1, binding())
    assert isOn(0.1, inverted)


def test_rows_follow_the_parameter() -> None:
    assert resolve(Row("k1", "a:X"), PARAMS["a:X"]) == binding(low=-1.0, high=1.0)._replace(label="X")
    switch = resolve(Row("b1", "a:On", group="g"), PARAMS["a:On"], auto=True)
    assert (switch.mode, switch.stepped, switch.group, switch.auto, switch.label) == ("toggle", True, "g", True, "Enable")
    menu = resolve(Row("k2", "a:Shape", low=1.0, curve="Cubic.In", label="Wave", color="ff0000"), PARAMS["a:Shape"])
    assert (menu.low, menu.high, menu.curve, menu.label, menu.color) == (1.0, 2.0, "Cubic.In", "Wave", "ff0000")
    assert menu.options == ("Sine", "Saw", "Square")


def test_manual_rows_win_on_their_pages() -> None:
    manual = [Row("k1", "a:X", 2), Row("pagedown", "page.next")]
    auto = (Row("k1", "a:Shape", 1), Row("k1", "a:On", 2), Row("k2", "a:X", 2), Row("k3", "a:Shape", 2))
    groups = [Group("g", rows=auto), Group("h", rows=(Row("k1", "b:W", 1), Row("k4", "b:W", 2)))]
    assert pageCount([*manual, *auto]) == 2
    assert pageCount([Row("k1", "a:X")]) == 1
    named = [row._replace(group="g") for row in auto]
    assert layered(manual, groups, 1) == [(manual[1], False), (named[0], True)]
    assert layered(manual, groups, 2) == [(manual[0], False), (manual[1], False), (named[3], True),
                                          (Row("k4", "b:W", 2, group="h"), True)]
    assert shown(manual, groups[0]) == [named[0], named[3]]


def test_a_page_row_replaces_the_every_page_rows_of_its_control() -> None:
    rows = [Row("k1", "a:X"), Row("k1", "a:Shape"), Row("k2", "a:On"), Row("k1", "a:On", 2)]
    assert onPage(rows, 1) == rows[:3]
    assert onPage(rows, 2) == [rows[2], rows[3]]


def test_bindings_skip_missing_parameters() -> None:
    manual = [Row("k1", "a:X", group="a"), Row("k2", "gone:Y"), Row("pagedown", "page.next")]
    bound = bindings(manual, [Group("g", rows=(Row("k3", "a:Shape", 1),))], 1, PARAMS, lcxl3())
    assert [(item.control, item.mode, item.group, item.auto) for item in bound] == [
        ("k1", "range", "a", False), ("pagedown", ACTION, "", False), ("k3", "range", "g", True)]
    assert missing(manual, PARAMS, lcxl3()) == ["gone:Y"]


def test_an_action_binds_on_a_button_only_and_is_missing_elsewhere() -> None:
    manual = [Row("k1", "page.next"), Row("s1", "preset.save", 1), Row("b1", "page.previous"), Row("x", "page.next")]
    bound = bindings(manual, [], 1, PARAMS, lcxl3())
    assert [item.control for item in bound] == ["b1", "x"]
    assert missing(manual, PARAMS, lcxl3()) == ["page.next", "preset.save"]


def test_actions_are_labelled_by_default() -> None:
    assert action(Row("pagedown", "page.next")).label == "Next page"
    assert action(Row("pagedown", "page.next", label="Down")).label == "Down"
