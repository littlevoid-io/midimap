"""The ports of a start (`core/detection.py`) on the device in memory: the pair kept by the answer, the next pair after
a timeout, the end after the last, reconnects, ports set by hand, and drivers that find nothing. The pairs and their
order: `test_mapper_candidates.py`."""
from __future__ import annotations

from littlelib.midi.mapper.core.connection import NO_ANSWER, SETTLE
from littlelib.midi.mapper.core.detection import TRY
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.memory import (
    MemoryDevice,
    MemoryFiles,
    MemoryHistory,
    MemoryStore,
)
from littlelib.midi.mapper.core.memorysurface import MemorySurface
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.core.registry import Registry
from littlelib.midi.mapper.drivers.catalog import DRIVERS
from littlelib.midi.mapper.drivers.generic import Generic
from littlelib.midi.mapper.drivers.identity import REQUEST
from littlelib.midi.mapper.drivers.settings import Settings
from mapper_helpers import lcxl3
from test_mapper_candidates import DAW, INPUTS, OUTPUTS, PLAIN, WINDOWS

DAW_ON = (0x9F, 12, 127)
# The answer of the XL3 to an identity request.
ANSWER = (0xF0, 0x7E, 0x00, 0x06, 0x02, 0x00, 0x20, 0x29, 0x48, 0x01, 0x00, 0x01, 0x01, 0x02, 0x0C, 0x1B, 0xF7)
FRAME = 1 / 60
AUTOMATIC = ("", "")


def started(device: MemoryDevice, inputs: list[str] = INPUTS, outputs: list[str] = OUTPUTS,
            active: bool = True) -> Host:
    """A host on `device`, which sees `inputs` and `outputs`, loaded with the XL3 profile and started (`active`)."""
    device.inputs, device.outputs = inputs, outputs
    registry = Registry()
    host = Host(Ports(MemoryStore(Active=active), registry, registry, MemoryFiles(), MemoryHistory(), device,
                      MemorySurface()))
    controls = lcxl3()
    host.load(controls, controls)
    host.connect(restart=False)
    return host


def wait(device: MemoryDevice, tries: int) -> None:
    """`tries` times `TRY` seconds, one after the other: each try that times out opens the next pair."""
    for _ in range(tries):
        device.advance(TRY)


def xl3(choice: tuple[str, str] = AUTOMATIC) -> MemoryDevice:
    """The XL3 in memory with the ports `choice` set by hand; both empty: found by name."""
    return MemoryDevice(DRIVERS["lcxl3"], choice=choice)


def test_the_best_pair_opens_and_its_answer_keeps_it() -> None:
    device = xl3()
    host = started(device)
    assert (device.tried, device.status) == ([DAW], "waiting for the device")
    device.advance(FRAME)
    host.receive(DAW_ON, device.now())
    wait(device, 3)
    assert (device.tried, device.ports, device.status) == ([DAW], DAW, "ready")


def test_without_an_answer_the_next_pair_opens_and_after_the_last_the_ports_close() -> None:
    device = xl3()
    started(device)
    device.advance(TRY)
    assert device.tried == [DAW, PLAIN]
    wait(device, 3)
    assert (device.tried, device.ports, device.status) == (WINDOWS, AUTOMATIC, NO_ANSWER)
    assert not any("MIDIOUT3" in pair[1] or "MIDIOUT4" in pair[1] for pair in device.tried)
    device.sent = []
    wait(device, 5)
    assert (device.sent, device.tried) == ([], WINDOWS)


def test_an_answer_to_an_earlier_pair_at_the_start_of_the_next_is_a_leftover() -> None:
    device = xl3()
    host = started(device)
    device.advance(TRY)
    host.receive(DAW_ON, device.now())
    assert (host.connection.ready, device.ports) == (False, PLAIN)


def test_the_own_identity_requests_of_each_pair_show_no_other_host() -> None:
    device = xl3()
    host = started(device)
    device.advance(TRY)
    host.receive(ANSWER, device.now())
    assert (device.sent.count(REQUEST), host.connection.sharing.shared) == (2, False)


def test_a_device_change_starts_the_detection_again_from_the_best_pair() -> None:
    device = xl3()
    host = started(device)
    device.advance(TRY)
    host.reconnect()
    device.advance(SETTLE / 2)
    assert (device.tried, device.ports) == ([DAW, PLAIN], AUTOMATIC)
    device.advance(SETTLE / 2)
    assert (device.tried, device.status) == ([DAW, PLAIN, DAW], "waiting for the device")


def test_no_port_of_the_device_opens_nothing() -> None:
    device = xl3()
    started(device, ["loopMIDI Port"], ["loopMIDI Port"])
    wait(device, 2)
    assert (device.tried, device.ports, device.status) == ([], AUTOMATIC, "device not connected")


def test_ports_set_by_hand_win_and_are_never_replaced() -> None:
    device = xl3(("MIDIIN2 (LCXL3 1 MIDI)", "LCXL3 1 MIDI"))
    started(device)
    wait(device, 5)
    assert (device.tried, device.status) == ([("MIDIIN2 (LCXL3 1 MIDI)", "LCXL3 1 MIDI")], "waiting for the device")


def test_a_driver_without_naming_finds_nothing_its_empty_ports_stay_empty() -> None:
    for settings in (Settings(), Settings(ready=DAW_ON)):
        device = MemoryDevice(Generic(settings), choice=AUTOMATIC)
        started(device)
        wait(device, 2)
        assert device.tried == [AUTOMATIC]


def test_a_device_off_is_released_on_the_best_pair_without_trying_others() -> None:
    device = xl3()
    started(device, active=False)
    wait(device, 2)
    assert (device.tried, device.status, device.sent) == ([DAW], "off", [(0x9F, 12, 0)])
