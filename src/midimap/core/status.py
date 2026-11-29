"""The status text of the device (`connection.py`), shown through `Device.show`: the device status, a note and a remark
of the host, and the note of another host on the device (`sharing.py`)."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from midimap.core.sharing import SHARED

if TYPE_CHECKING:
    from midimap.core.device import Device
    from midimap.core.sharing import Sharing


class Status:
    """`status`: the text shown: a note of the host in place of the device status while it lasts, then a remark of the
    host, then `SHARED` while another host uses the device (`sharing`, set by `Connection`). `changed` is called when
    the text changes."""

    sharing: Sharing

    def __init__(self, device: Device, changed: Callable[[], None]):
        self._device = device
        self._changed = changed
        self.status = ""
        # The status of the device, shown again after a note; the note of the host, until the next device status; its
        # remark, until the next.
        self._state = self._note = self._remark = ""

    def note(self, text: str) -> None:
        """Shows `text` of the host (an invalid table) in place of the device status."""
        self._note = text
        self._render()
        self._changed()

    def remark(self, text: str) -> None:
        """Shows `text` of the host (device folders left out) after the status until the next remark; empty: none."""
        self._remark = text
        self._update()

    def clear(self) -> None:
        """Shows the device status again, in place of a note."""
        self._show(self._state)

    def _show(self, text: str) -> None:
        self._state, self._note = text, ""
        self._update()

    def _update(self) -> None:
        if self._render():
            self._changed()

    def _render(self) -> bool:
        """Shows the note or the device status, the remark, and `SHARED` while another host uses the device; True when
        the text changed."""
        shared = SHARED if self.sharing.shared else ""
        text = ", ".join(part for part in (self._note or self._state, self._remark, shared) if part)
        changed = text != self.status
        self.status = text
        self._device.show(text)
        return changed
