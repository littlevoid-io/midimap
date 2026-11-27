"""Where and how large the panel window is. `window_panel`, a Window COMP showing `panel`, opens at `Panelx`,
`Panely`, `Panelwidth`, `Panelheight` of midimap; `store` writes the open window's place back to them, so a
project save keeps it. Units: those of the window (`dpiscaling` Use DPI Scale: panel units), from the bottom left of
the primary display. A window has no event for a move: `store` runs when a resize settles, when the pointer enters or
leaves the panel, and before a project save."""
from __future__ import annotations

from collections.abc import Callable

import midimap.td.base.td as td
from midimap.td.base.params import requirePar, setIfChanged


class Place:
    """`midimap`: the midimap COMP, which holds the pars."""

    def __init__(self, ownerComp: COMP, midimap: Callable[[], OP]):
        self._comp, self._midimap = ownerComp, midimap

    def open(self) -> None:
        """Opens the window at the stored place; an open one comes to the front where it is."""
        window = self._window()
        if window.isOpen:
            window.setForeground()
            return
        pars = self._midimap().par
        width, height = int(pars.Panelwidth.eval()), int(pars.Panelheight.eval())
        self._comp.par.w.val, self._comp.par.h.val = width, height
        window.par.winw.val, window.par.winh.val = width, height
        window.par.winoffsetx.val, window.par.winoffsety.val = int(pars.Panelx.eval()), int(pars.Panely.eval())
        window.par.winopen.pulse()

    def store(self) -> None:
        """Writes the place of the open window to the pars of midimap; nothing while it is closed."""
        window = self._window()
        if not window.isOpen:
            return
        midimap = self._midimap()
        place = {"Panelx": window.x, "Panely": window.y, "Panelwidth": window.contentWidth,
                 "Panelheight": window.contentHeight}
        for name, value in place.items():
            setIfChanged(requirePar(midimap, name), "val", value)

    def _window(self) -> windowCOMP:
        return self._comp.opex("window_panel").asType(td.windowCOMP)
