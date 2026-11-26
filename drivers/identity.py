"""The MIDI identity request (universal SysEx, General Information): a host asks the device who it is, and the device
answers on its port, to every host that has the port open. A request or an answer the host did not ask for is a sign of
another host on the device (`core/sharing.py`)."""
from __future__ import annotations

from littlelib.midi.mapper.drivers.generic import Report
from littlelib.midi.mapper.drivers.settings import END, SYSEX, Message

# Non-realtime universal SysEx, General Information; byte 4: 1 a request, 2 an answer.
UNIVERSAL, INFORMATION = 0x7E, 0x06
ASKED, ANSWERED = 1, 2
# To every device on the port (device ID 7F).
REQUEST: Message = (SYSEX, UNIVERSAL, 0x7F, INFORMATION, ASKED, END)
# The name of the report of either; its value is ASKED or ANSWERED.
IDENTITY = "identity"


def decode(message: Message) -> Report | None:
    """The report of an identity request or answer, of any device ID; None for other messages."""
    if len(message) < len(REQUEST) or (message[0], message[1], message[3]) != (SYSEX, UNIVERSAL, INFORMATION):
        return None
    return Report(IDENTITY, message[4]) if message[4] in (ASKED, ANSWERED) else None
