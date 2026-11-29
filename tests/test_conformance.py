"""Every device folder of `devices/` against the driver contract (`docs/agents/new-device-driver.md`): its tables parse,
its driver loads, start and stop are well-formed MIDI, every control decodes from its own source message, feedback of a
changed state is well-formed MIDI, and nothing is sent when nothing changed. The probe logs: `test_probes.py`.

`--devices <folder>`: the device folders of `<folder>` (a project's `devices`) in place of the built-in ones, each loaded
from its files as the project catalog loads it (`devices/loader.py`)."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.core.events import Input, State
from midimap.core.presets import textCells
from midimap.core.profile import SOURCE, Control, bindable, parseProfile, sourceStatus
from midimap.devices.catalog import DEVICES, FOLDER, PROFILE, TABLE, devices, driver
from midimap.devices.loader import load
from midimap.drivers.driver import Driver, bySource
from midimap.drivers.midi import END, STATUS, SYSEX, Message

# Channel messages with one data byte: program change, channel pressure.
SHORT = (0xC0, 0xD0)


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    """`device`: each device folder, built in or of `--devices`."""
    if "device" in metafunc.fixturenames:
        root: Path | None = metafunc.config.getoption("devices")
        names = list(DEVICES) if root is None else sorted(devices(root))
        metafunc.parametrize("device", [(root or FOLDER) / name for name in names], ids=names)


def found(device: Path) -> Driver:
    """The driver of the folder `device`: of the catalog when built in, else loaded from its files."""
    return DEVICES[device.name] if device.parent == FOLDER else load(device)


def controls(device: Path) -> list[Control]:
    return bindable(parseProfile(textCells((device / PROFILE).read_text(encoding="utf-8"))))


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


def test_the_driver_loads_from_the_folder_on_its_table(device: Path) -> None:
    loaded = driver(device) if device.parent == FOLDER else load(device)
    assert isinstance(loaded, Driver) and type(load(device)).__name__ == type(loaded).__name__
    assert device.parent != FOLDER or type(loaded) is type(DEVICES[device.name])
    assert loaded.SUPPORT.naming == loaded.settings.naming and (device / TABLE).is_file()
    assert set(loaded.FLOORS) <= {"encoder", "fader", "button"}


def test_start_and_stop_are_well_formed(device: Path) -> None:
    driven, profiled = found(device), controls(device)
    messages = [*driven.start(profiled), *driven.start(profiled, relative=True), *driven.stop()]
    assert [message for message in messages if not wellFormed(message)] == []


def test_every_control_decodes_from_its_own_source_message(device: Path) -> None:
    driven, profiled = found(device), controls(device)
    sources = bySource(profiled)
    for control in profiled:
        for value in (0, 65, 127):
            event = driven.decode(sources, sourceMessage(control, value))
            assert isinstance(event, Input) and event.control == control.name, (control.name, value, event)


def test_feedback_of_a_change_is_well_formed_and_nothing_unchanged_is_sent(device: Path) -> None:
    driven, profiled = found(device), controls(device)
    floors = driven.SUPPORT.floors
    states, cleared = [bound(control) for control in profiled], [unbound(control) for control in profiled]
    known = {state.control: state for state in states}
    sent = [*driven.feedback(profiled, {}, states, floors), *driven.feedback(profiled, known, cleared, floors)]
    sent += [message for control in profiled for message in driven.position(control, 0.5)]
    sent += driven.title("Préset", "Page 1 / 2", "Layer 2 Draft")
    assert [message for message in sent if not wellFormed(message)] == []
    assert driven.feedback(profiled, known, states, floors) == []
