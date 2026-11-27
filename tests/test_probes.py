"""The probe log of a device (`tests/probes/<id>.tsv`, `tools/probelog.py`) replayed through its driver: every
logged message of a profile source decodes to the control of that source; messages of sources outside the profile
(keys, Shift variants, a mirror port: the notes' "Not in the profile") are skipped. A device that answers the start
has the answer in its log."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Input
from midimap.core.profile import sourceName
from midimap.devices.catalog import DEVICES, FOLDER
from midimap.drivers.driver import bySource
from midimap.drivers.identity import IDENTITY
from midimap.drivers.midi import Message, Report
from tools.probelog import parseLog, received

from .helpers import REPO
from .test_conformance import controls

PROBES = REPO / "tests" / "probes"
LOGS = sorted(path for path in PROBES.glob("*.tsv") if path.stem in DEVICES)


def messages(log: Path) -> list[Message]:
    return [entry.message for entry in received(parseLog(log.read_text(encoding="utf-8")))]


def profiled(message: Message, sources: set[str]) -> bool:
    return len(message) == 3 and sourceName(message[0], message[1]) in sources


def test_every_probe_log_belongs_to_a_device() -> None:
    assert sorted(path.stem for path in PROBES.glob("*.tsv")) == [path.stem for path in LOGS]


@pytest.mark.parametrize("log", LOGS, ids=[path.stem for path in LOGS])
def test_each_logged_message_of_a_profile_source_decodes_to_its_control(log: Path) -> None:
    found, sources = DEVICES[log.stem], bySource(controls(FOLDER / log.stem))
    replayed = [message for message in messages(log) if profiled(message, set(sources))]
    wrong = []
    for message in replayed:
        event = found.decode(sources, message)
        expected = sources[sourceName(message[0], message[1]) or ""].name
        if not isinstance(event, Input) or event.control != expected:
            wrong.append((message, expected, event))
    assert replayed and wrong == []


@pytest.mark.parametrize("log", LOGS, ids=[path.stem for path in LOGS])
def test_a_device_that_answers_the_start_has_the_answer_in_its_log(log: Path) -> None:
    found = DEVICES[log.stem]
    events = [found.decode(bySource(controls(FOLDER / log.stem)), message) for message in messages(log)]
    reports = [event for event in events if isinstance(event, Report) and event.name != IDENTITY]
    assert any(found.ready(report) for report in reports) == found.HANDSHAKE
