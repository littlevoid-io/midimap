"""midimap session: control input to parameter writes, soft takeover, states and encoder sync."""
from __future__ import annotations

from typing import Any

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Result, State, Write
from midimap.core.lights import Light
from midimap.core.params import (
    ACTION,
    AUTO_COLOR,
    MANUAL_COLOR,
    Binding,
)
from midimap.core.spec import LINEAR
from midimap.drivers import generic

from .helpers import Host, binding, lcxl3, vectors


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


@pytest.mark.parametrize("start", [0.5, 0.3, 0.9])
def test_a_tick_up_and_a_tick_down_return_to_the_start_value(start: float) -> None:
    host = Host([binding()], X=start)
    host.send("k1", 1, relative=True)
    assert host.send("k1", -1, relative=True) == [Write("a:X", start)]


def test_the_generic_feedback_of_the_middle_value_is_64() -> None:
    host = Host([binding()], X=0.5)
    assert (host.state("k1").position, generic.level(host.state("k1"))) == (0.5, 64)


def test_encoders_sync_after_an_edit_outside_midimap() -> None:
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
    assert host.state("b1") == State("b1", "a:On", "On", 1.0, AUTO_COLOR, "g", "a:On", True, light=Light("toggle", index=1),
                                       curve=LINEAR)
    assert host.state("pagedown") == State("pagedown", "page.next", "", None, MANUAL_COLOR, "", "page.next",
                                           light=Light(ACTION))
    assert host.state("k2") == State("k2", "", "", None, None, "")


def expected(result: list[Any]) -> tuple[Any, ...]:
    """A result of the vectors: `[target, value]` a write, `[name]` an action."""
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
        if "shown" in step:
            assert host.shown() == step["shown"]
        if "pickup" in step:
            assert [state.control for state in host.session.states(host.read) if state.pickup] == step["pickup"]
