"""midimap switches on encoders and faders: a toggle, a pulse or a momentary is on from the middle up; it writes only
when the control crosses the middle, without soft takeover; its control keeps its position."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Write

from .helpers import Host, binding


def toggle(control: str, turn: bool = False) -> Host:
    host = Host([], On=0.0)
    host.session.bind([binding(control, "a:On", "toggle", stepped=True, style="toggle")], turn)
    return host


def pulse(control: str, style: str = "pulse") -> Host:
    return Host([binding(control, "a:Fire", "pulse", stepped=True, style=style)], Fire=0.0)


def fired(host: Host, control: str, value: float, relative: bool = False) -> list[float]:
    """The values written by one input; a pulse keeps no value."""
    written = [result.value for result in host.send(control, value, relative) if isinstance(result, Write)]
    host.values["a:Fire"] = 0.0
    return written


def test_a_pulse_on_an_encoder_fires_once_on_the_way_up() -> None:
    host = pulse("k1")
    steps = [fired(host, "k1", value) for value in (0.3, 0.6, 0.7, 0.9, 0.4, 0.8)]
    assert steps == [[], [1.0], [], [], [0.0], [1.0]]
    assert host.state("k1").position == 0.8


def test_a_pulse_on_an_encoder_keeps_its_position_for_relative_ticks() -> None:
    host = pulse("k1")
    assert fired(host, "k1", 70, relative=True) == [1.0]
    assert fired(host, "k1", 1, relative=True) == []
    [(control, position)] = host.session.syncs(host.session.states(host.read))
    assert (control, position) == ("k1", pytest.approx(71 / 127))


def test_a_toggle_on_an_encoder_is_on_from_the_middle_up() -> None:
    host = toggle("k1")
    assert [host.send("k1", value) for value in (63 / 127, 64 / 127, 1.0)] == [[], [Write("a:On", 1.0)], []]
    assert (host.values["a:On"], host.state("k1").position) == (1.0, 1.0)
    assert host.send("k1", 0.2) == [Write("a:On", 0.0)]


def test_a_toggle_set_elsewhere_moves_its_encoder_to_its_end() -> None:
    host = toggle("k1")
    host.send("k1", 0.7)
    host.values["a:On"] = 0.0
    assert host.state("k1").position == pytest.approx(0.0)


def test_a_switch_on_a_fader_needs_no_pickup() -> None:
    host = toggle("s1")
    assert host.send("s1", 0.9) == [Write("a:On", 1.0)]
    assert host.send("s1", 0.3) == [Write("a:On", 0.0)]
    assert host.state("s1").pickup is False
    momentary = pulse("s2", "momentary")
    assert [momentary.send("s2", value) for value in (0.8, 0.2)] == [[Write("a:Fire", 1.0)], [Write("a:Fire", 0.0)]]


def test_a_toggle_that_switches_by_direction_follows_relative_ticks_without_an_end() -> None:
    host = toggle("k1", turn=True)
    steps = [host.send("k1", ticks, relative=True) for ticks in (1, 3, -1, -1, 1)]
    assert steps == [[Write("a:On", 1.0)], [], [Write("a:On", 0.0)], [], [Write("a:On", 1.0)]]
    assert host.state("k1").position == 1.0


def test_a_toggle_that_switches_by_direction_keeps_an_absolute_encoder_at_rest() -> None:
    host = toggle("k1", turn=True)
    assert host.session.syncs(host.session.states(host.read)) == [("k1", 64 / 127)]
    steps = [host.send("k1", value / 127) for value in (65, 66, 64, 63, 62)]
    assert steps == [[Write("a:On", 1.0)], [], [], [Write("a:On", 0.0)], []]
    assert host.state("k1").position == 0.0
    assert host.session.syncs(host.session.states(host.read)) == [("k1", 64 / 127)]


def test_only_toggles_on_encoders_switch_by_direction() -> None:
    fader = toggle("s1", turn=True)
    assert [fader.send("s1", value) for value in (0.2, 0.3, 0.6)] == [[], [], [Write("a:On", 1.0)]]
    host = Host([], Fire=0.0)
    host.session.bind([binding("k1", "a:Fire", "pulse", stepped=True, style="pulse")], True)
    assert [fired(host, "k1", value) for value in (0.3, 0.4, 0.6)] == [[], [], [1.0]]
