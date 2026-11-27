"""The address of the panel for another machine (`Panelurl`): its QR code window (`window_qr`, `panel_qr`), opened
in the browser of this machine or copied to the clipboard from there."""
from __future__ import annotations

from collections.abc import Callable

import littlelib.midi.mapper.base.td as td


class Share:
    """`url` gives `Panelurl` of the mapper: empty while `Panelactive` or `Panelnetworkaccess` is off."""

    def __init__(self, ownerComp: COMP, url: Callable[[], str]):
        self._comp, self._url = ownerComp, url

    def show(self) -> None:
        """Opens `window_qr` at the cursor, moved onto its display. Nothing while `Panelurl` is empty."""
        if self._url():
            self._comp.opex("window_qr").asType(td.windowCOMP).par.winopen.pulse()

    def close(self) -> None:
        """Closes an open `window_qr` once `Panelurl` is empty: `Panelactive` or `Panelnetworkaccess` turned off."""
        window = self._comp.opex("window_qr").asType(td.windowCOMP)
        if window.isOpen and not self._url():
            window.par.winclose.pulse()

    def open(self) -> None:
        """Opens `Panelurl` in the default browser."""
        if url := self._url():
            td.ui.viewFile(url)

    def copy(self) -> None:
        """Puts `Panelurl` on the clipboard; `copy` of `panel_qr` shows "Copied" while `timer_copied` runs."""
        if url := self._url():
            td.ui.clipboard = url
            self._comp.opex("panel_qr/timer_copied").asType(td.timerCHOP).par.start.pulse()
