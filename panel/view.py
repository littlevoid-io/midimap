"""What `panel` shows while its size changes (`docs/panel.md#size`). A new size of the page (`Resize`) first holds
the last frame: `cache_hold` takes it in this frame, `Held` switches the panel to it (blurred), and the size reaches
`webrender` one frame later, when the texture goes black. The live page shows again once it reports that size
(`link.size`); `Wake` nudges a browser that stalls. `write(name, value)` sets the dependable properties `Resolution`
and `Held` of `PanelExt`, which the expressions of `webrender` and `switch_view` read."""
from __future__ import annotations

from collections.abc import Callable
from logging import Logger
from typing import Any

import littlelib.td as td
from littlelib.midi.mapper.panel.place import Place
from littlelib.midi.mapper.panel.size import Resize, Size
from littlelib.midi.mapper.panel.stall import Point, Wake


class View:
    """`mouse`: the point the page last got and whether the left button is held (`Mouse.last`); `mapper`: the mapper
    COMP, which holds the place of the window."""

    def __init__(self, ownerComp: containerCOMP, write: Callable[[str, Any], None],
                 mouse: Callable[[], tuple[Point, bool]], mapper: Callable[[], OP], logger: Logger):
        self._comp, self._write = ownerComp, write
        self._resize = Resize(ownerComp, self._apply)
        self._wake = Wake(lambda: ownerComp.opex("webrender").asType(td.webrenderTOP), mouse, logger)
        self._place = Place(ownerComp, mapper)
        self.held = False

    @property
    def size(self) -> Size:
        return self._resize.size

    def changed(self) -> None:
        """The panel may have a new size (`screenw`, `screenh`)."""
        self._resize.changed()

    def open(self) -> None:
        self._place.open()
        self._resize.changed()

    def store(self) -> None:
        self._place.store()

    def painted(self, size: Size) -> None:
        """The page painted at `size` (device pixels): the live page shows once it is the size applied."""
        if self._wake.painted(size):
            self._hold(False)

    def show(self, size: Size) -> None:
        """The size reaches `webrender`; the page is expected to report it."""
        self._write("Resolution", size)
        self._wake.expect(size)

    def _apply(self, size: Size) -> None:
        """A resize settled at a new size: the held frame shows from this frame on, the size from the next."""
        self._place.store()
        if self.held:
            self.show(size)
            return
        self._comp.opex("cache_hold").asType(td.cacheTOP).par.activepulse.pulse()
        self._hold(True)
        td.run("args[0].show(args[1])", self, size, delayFrames=1)

    def _hold(self, held: bool) -> None:
        self.held = held
        self._write("Held", held)
