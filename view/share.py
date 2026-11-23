"""The address of the screen map for another machine (`Mapurl`): its QR code window (`window_qr`, `panel_qr`), opened
in the browser of this machine or copied to the clipboard from there."""
from __future__ import annotations

from collections.abc import Callable

import littlelib.td as td


class Share:
    """`url` gives `Mapurl` of the surface: empty while `Map` or `Mapremote` is off."""

    def __init__(self, ownerComp: COMP, url: Callable[[], str]):
        self._comp, self._url = ownerComp, url

    def show(self) -> None:
        """Opens `window_qr` at the cursor, moved onto its display. Nothing while `Mapurl` is empty."""
        if self._url():
            self._comp.opex("window_qr").asType(td.windowCOMP).par.winopen.pulse()

    def open(self) -> None:
        """Opens `Mapurl` in the default browser."""
        if url := self._url():
            td.ui.viewFile(url)

    def copy(self) -> None:
        """Puts `Mapurl` on the clipboard; `copy` of `panel_qr` shows "Copied" while `timer_copied` runs."""
        if url := self._url():
            td.ui.clipboard = url
            self._comp.opex("panel_qr/timer_copied").asType(td.timerCHOP).par.start.pulse()
