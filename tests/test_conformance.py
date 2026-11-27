"""Every device folder of `devices/` against the driver contract (`docs/new-device-driver.md`): its tables parse, its
driver loads, start and stop are well-formed MIDI, every control decodes from its own source message, feedback of a
changed state is well-formed MIDI, and nothing is sent when nothing changed. The probe logs: `test_probes.py`."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Input, State
from midimap.core.presets import textCells
from midimap.core.profile import SOURCE, Control, bindable, parseProfile, sourceStatus
from midimap.devices.catalog import DEVICES, FOLDER, TABLE, driver, profile
from midimap.drivers.driver import Driver, bySource
from midimap.drivers.midi import END, STATUS, SYSEX, Message

NAMES = list(DEVICES)
# Channel messages with one data byte: program change, channel pressure.
SHORT = (0xC0, 0xD0)


def controls(device: str) -> list[Control]:
    return bindable(parseProfile(textCells(profile(device).read_text(encoding="utf-8"))))


def wellFormed(message: Message) -> bool:
    """A channel message with its data bytes, or SysEx from `F0` to `F7`; every data byte 0-127."""
    status, *data = message
    if status == SYSEX:
        return bool(data) and data[-1] == END and all(byte < STATUS for byte in data[:-1])
    size = 1 if status & 0xF0 in SHORT else 2
    return STATUS <= status < SYSEX and len(data) == size and all(0 <= byte < STATUS for byte in data)


def bound(control: Control) -> State:
    return State(control.name, "Size", "0.50", 0.5, "ff8000", "")


def unbound(control: Control) -> State:
    return State(control.name, "", "", None, None, "")


def sourceMessage(control: Control, value: int) -> Message:
    match = SOURCE.match(control.source)
    assert match is not None
    return (sourceStatus(control.source), int(match[3] or 0), value)


@pytest.mark.parametrize("device", NAMES)
def test_the_driver_loads_from_the_folder_on_its_table(device: str) -> None:
    loaded = driver(FOLDER / device)
    assert isinstance(loaded, Driver) and type(loaded) is type(DEVICES[device])
    assert loaded.SUPPORT.naming == loaded.settings.naming and (FOLDER / device / TABLE).is_file()
    assert set(loaded.FLOORS) <= {"encoder", "fader", "button"}


@pytest.mark.parametrize("device", NAMES)
def test_start_and_stop_are_well_formed(device: str) -> None:
    found, profiled = DEVICES[device], controls(device)
    messages = [*found.start(profiled), *found.start(profiled, relative=True), *found.stop()]
    assert [message for message in messages if not wellFormed(message)] == []


@pytest.mark.parametrize("device", NAMES)
def test_every_control_decodes_from_its_own_source_message(device: str) -> None:
    found, profiled = DEVICES[device], controls(device)
    sources = bySource(profiled)
    for control in profiled:
        for value in (0, 65, 127):
            event = found.decode(sources, sourceMessage(control, value))
            assert isinstance(event, Input) and event.control == control.name, (control.name, value, event)


@pytest.mark.parametrize("device", NAMES)
def test_feedback_of_a_change_is_well_formed_and_nothing_unchanged_is_sent(device: str) -> None:
    found, profiled = DEVICES[device], controls(device)
    floors = found.SUPPORT.floors
    states, cleared = [bound(control) for control in profiled], [unbound(control) for control in profiled]
    known = {state.control: state for state in states}
    sent = [*found.feedback(profiled, {}, states, floors), *found.feedback(profiled, known, cleared, floors)]
    sent += [message for control in profiled for message in found.position(control, 0.5)]
    sent += found.title("Préset", "Page 1 / 2", "Layer 2 Draft")
    assert [message for message in sent if not wellFormed(message)] == []
    assert found.feedback(profiled, known, states, floors) == []
