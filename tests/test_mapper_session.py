"""Mapper session: control input to parameter writes, soft takeover, states and encoder sync."""
from __future__ import annotations

from typing import Any

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.events import Action, Result, Shown, State, Write
from littlelib.midi.mapper.core.lights import Light
from littlelib.midi.mapper.core.params import (
    ACTION,
    AUTO_COLOR,
    LINEAR,
    MANUAL_COLOR,
    Binding,
)
from mapper_helpers import Host, binding, lcxl3, vectors


def test_absolute_encoder_writes_the_curved_range() -> None:
    host = Host([binding(low=0.1, high=0.6, curve="Quadratic.In")], X=0.1)
    assert host.send("k1", 0.5) == [("a:X", pytest.approx(0.225))]
    assert host.send("k9", 0.5) == []


def test_relative_encoder_steps_from_the_parameter() -> None:
    host = Host([binding(low=0.0, high=127.0)], X=64.0)
    assert host.send("k1", 3.0, relative=True) == [("a:X", pytest.approx(67.0))]
    host.values["a:X"] = 10.0
    assert host.send("k1", -1.0, relative=True) == [("a:X", pytest.approx(9.0))]
    assert host.send("k1", -50.0, relative=True) == [("a:X", pytest.approx(0.0))]


def test_one_control_drives_every_bound_target() -> None:
    host = Host([binding(), binding(target="a:Y", low=10.0, high=20.0)], X=0.0, Y=10.0)
    assert host.send("k1", 1.0) == [Write("a:X", 1.0), Write("a:Y", 20.0)]


def test_buttons_toggle_pulse_and_run_actions() -> None:
    host = Host([binding("b1", "a:On", "toggle", stepped=True), binding("b2", "a:Fire", "pulse", stepped=True),
                 binding("pagedown", "page.next", ACTION)], On=0.0, Fire=0.0)
    assert host.send("b1", 1.0) == [Write("a:On", 1.0)]
    assert host.send("b1", 0.0) == []
    assert host.send("b1", 1.0) == [Write("a:On", 0.0)]
    assert [host.send("b2", 1.0), host.send("b2", 0.0)] == [[Write("a:Fire", 1.0)], [Write("a:Fire", 0.0)]]
    assert [host.send("pagedown", 1.0), host.send("pagedown", 0.0)] == [[Action("page.next")], []]


def test_button_steps_a_menu_once_per_press_and_wraps() -> None:
    host = Host([binding("b1", "a:Shape", low=0.0, high=2.0, stepped=True, options=("Sine", "Saw", "Square"),
                         style="menu")], Shape=0.0)
    assert host.send("b1", 1.0) == [Write("a:Shape", 1.0)]
    assert host.send("b1", 0.0) == []
    assert host.values["a:Shape"] == 1.0
    assert [host.send("b1", 1.0), host.send("b1", 0.0)] == [[Write("a:Shape", 2.0)], []]
    assert host.send("b1", 1.0) == [Write("a:Shape", 0.0)]


def test_button_steps_an_int_in_its_range_either_way_round() -> None:
    host = Host([binding("b1", "a:N", low=3.0, high=1.0, stepped=True, style="int")], N=2.0)
    assert [host.send("b1", 1.0), host.send("b1", 0.0), host.send("b1", 1.0)] == [[Write("a:N", 3.0)], [],
                                                                                  [Write("a:N", 1.0)]]
    host.values["a:N"] = 7.0
    assert host.send("b1", 1.0) == [Write("a:N", 1.0)]


def test_fader_waits_until_it_reaches_or_crosses_the_value() -> None:
    host = Host([binding("s1")], X=0.5)
    assert host.send("s1", 0.1) == []
    assert host.send("s1", 0.3) == []
    assert host.send("s1", 0.49) == [Write("a:X", 0.49)]
    assert host.send("s1", 0.9) == [Write("a:X", 0.9)]
    host.values["a:X"] = 0.2
    assert host.send("s1", 0.8) == []
    assert host.send("s1", 0.1) == [Write("a:X", 0.1)]


def test_fader_needs_pickup_again_on_another_page() -> None:
    host = Host([binding("s1")], X=0.5, Y=0.0)
    assert host.send("s1", 0.5) == [Write("a:X", 0.5)]
    host.session.bind([binding("s1", "a:Y")])
    assert host.send("s1", 0.6) == []
    assert host.send("s1", 0.02) == [Write("a:Y", 0.02)]


def test_stepped_encoder_keeps_its_place_inside_a_step() -> None:
    host = Host([binding(low=0.0, high=3.0, stepped=True)], X=0.0)
    assert host.send("k1", 10 / 127) == [Write("a:X", 0.0)]
    states = host.session.states(host.read)
    assert host.state("k1").position == pytest.approx(10 / 127)
    assert host.session.syncs(states) == []


def test_encoders_sync_after_an_edit_outside_the_mapper() -> None:
    host = Host([binding(), binding("s1", "a:Y")], X=0.0, Y=0.0)
    host.send("k1", 0.5)
    assert host.session.syncs(host.session.states(host.read)) == []
    host.values.update({"a:X": 1.0, "a:Y": 1.0})
    states = host.session.states(host.read)
    assert host.session.syncs(states) == [("k1", pytest.approx(1.0))]
    assert host.session.syncs(states) == []


def test_states_describe_every_control() -> None:
    host = Host([binding(low=0.0, high=10.0, color="ff8000", group="a"), binding("b1", "a:On", "toggle", stepped=True, group="g", auto=True),
                 binding("pagedown", "page.next", ACTION), binding("ghost", "a:X")], X=2.5, On=1.0)
    assert len(host.session.states(host.read)) == len(lcxl3())
    assert host.state("k1") == ("k1", "a:X", "2.5", pytest.approx(0.25), "ff8000", "a", "a:X", False, False,
                                Light("float"), LINEAR, None, False, 1)
    assert host.state("b1") == State("b1", "a:On", "On", 1.0, AUTO_COLOR, "g", "a:On", True, light=Light("toggle"),
                                       curve=LINEAR)
    assert host.state("pagedown") == State("pagedown", "page.next", "", None, MANUAL_COLOR, "", "page.next",
                                           light=Light(ACTION))
    assert host.state("k2") == State("k2", "", "", None, None, "")


def expected(result: list[Any] | dict[str, int]) -> tuple[Any, ...]:
    """A result of the vectors: `[target, value]` a write, `[name]` an action, `{"layer": n}` a layer shown."""
    if isinstance(result, dict):
        return Shown(result["layer"])
    return (result[0], pytest.approx(result[1])) if len(result) == 2 else (result[0],)


def bindingOf(cells: dict[str, Any]) -> Binding:
    """A binding of the vectors: the cells that differ from `binding()`."""
    rest: dict[str, Any] = {key: value for key, value in cells.items() if key != "options"}
    return binding(**rest, options=tuple(cells.get("options", ())))


def stepped(host: Host, step: dict[str, Any]) -> list[Result]:
    """The results of a step of the vectors: device `input` or page `drive`."""
    return host.drive(*step["drive"]) if "drive" in step else host.send(*step["input"])


@pytest.mark.parametrize("case", vectors("session"), ids=lambda case: case["name"])
def test_session_input_vectors(case: dict[str, Any]) -> None:
    host = Host([bindingOf(cells) for cells in case["bindings"]])
    host.values = dict(case["values"])
    for step in case["steps"]:
        host.values.update(step.get("set", {}))
        assert stepped(host, step) == [expected(result) for result in step["results"]]
        if "pickup" in step:
            assert [state.control for state in host.session.states(host.read) if state.pickup] == step["pickup"]
