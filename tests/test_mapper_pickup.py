"""Mapper pickup: the physical position of each control and whether a fader waits for soft takeover."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.session import Session
from mapper_helpers import Host, binding, lcxl3


def test_a_fader_waits_for_pickup_until_it_holds_the_value() -> None:
    host = Host([binding("s1")], X=0.5)
    assert (host.state("s1").physical, host.state("s1").pickup) == (None, False)
    host.send("s1", 0.1)
    assert (host.state("s1").physical, host.state("s1").pickup) == (0.1, True)
    host.send("s1", 0.49)
    assert (host.state("s1").physical, host.state("s1").pickup) == (0.49, False)
    host.values["a:X"] = 0.8
    assert host.state("s1").pickup


def test_a_fader_keeps_its_position_on_another_page() -> None:
    host = Host([binding("s1")], X=0.5, Y=0.0)
    host.send("s1", 0.5)
    host.session.bind([binding("s1", "a:Y")])
    assert (host.state("s1").physical, host.state("s1").pickup) == (0.5, True)
    host.session.bind([])
    assert (host.state("s1").physical, host.state("s1").pickup) == (0.5, False)


def test_unbound_controls_report_their_position() -> None:
    host = Host([])
    host.send("k2", 0.25)
    host.send("b1", 1.0)
    assert [host.state(name).physical for name in ("k2", "b1", "k3")] == [0.25, 1.0, None]
    host.send("b1", 0.0)
    assert host.state("b1").physical == 0.0


def test_encoders_never_wait_and_relative_ticks_have_no_position() -> None:
    host = Host([binding(), binding("k2", "a:Y")], X=0.0, Y=0.5)
    host.send("k2", 3.0, relative=True)
    assert host.state("k2").physical is None
    host.send("k1", 0.9)
    host.values["a:X"] = 0.2
    assert (host.state("k1").physical, host.state("k1").pickup) == (0.9, False)
    host.session.syncs(host.session.states(host.read))
    assert host.state("k1").physical == pytest.approx(0.2)


def test_a_new_session_keeps_the_positions_the_host_cannot_set() -> None:
    host = Host([binding("s1"), binding("k1", "a:Y")], X=0.5, Y=0.5)
    host.send("s1", 0.2)
    host.send("k1", 0.7)
    session = Session(lcxl3(), physical=host.session.physical)
    session.bind([binding("s1", "a:Y")])
    states = {state.control: state for state in session.states(host.read)}
    assert (states["s1"].physical, states["s1"].pickup, states["k1"].physical) == (0.2, True, None)


def test_a_fader_near_the_value_does_not_wait() -> None:
    host = Host([binding("s1")], X=0.0)
    host.send("s1", 0.5)
    assert host.state("s1").pickup
    host.send("s1", 0.0)
    host.values["a:X"] = 0.02
    assert not host.state("s1").pickup
