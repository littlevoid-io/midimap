"""midimap page input (`Session.drive`): device positions stay, encoders follow. The writes on the TD pars:
`test_targets.py`."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from .helpers import Host, binding


def test_a_drive_moves_no_device_position_and_a_far_fader_waits() -> None:
    host = Host([binding("s1")], X=0.5)
    host.send("s1", 0.5)
    assert host.drive("s1", 0.8) == [("a:X", pytest.approx(0.8))]
    assert (host.state("s1").physical, host.state("s1").pickup) == (0.5, True)


def test_a_fader_the_device_never_sent_does_not_wait_after_a_drive() -> None:
    host = Host([binding("s1")], X=0.5)
    host.drive("s1", 0.7)
    assert (host.state("s1").physical, host.state("s1").pickup) == (None, False)


def test_an_encoder_gets_its_driven_position_on_the_next_sync() -> None:
    host = Host([binding()], X=0.0)
    host.send("k1", 0.1)
    host.drive("k1", 0.5)
    states = host.session.states(host.read)
    assert host.session.syncs(states) == [("k1", pytest.approx(0.5))]
    assert host.session.syncs(states) == []
