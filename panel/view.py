"""What `panel` shows while its size changes (`docs/panel.md#size`). A new size of the page (`Resize`) first holds
the last frame: `cache_hold` takes the live frame in this frame (only one with a frame of the page), `Held` switches
the panel to it (blurred), and the size reaches `webrender` one frame later, when the texture goes black. The live page
shows again once the page reported that size and `webrender` holds a frame (`stall.py`); until then a look runs once
per frame and asks the page to repaint (`repaint`) when it stalls. `write(name, value)` sets the dependable properties
`Resolution` and `Held` of `PanelExt`, which the expressions of `webrender` and `switch_view` read."""
from __future__ import annotations

from collections.abc import Callable
from logging import Logger
from typing import Any

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.panel.place import Place
from littlelib.midi.mapper.panel.size import Resize, Size, milliseconds
from littlelib.midi.mapper.panel.stall import Release, framed


class View:
    """`repaint` asks the page of `webrender` for a repaint; `mapper`: the mapper COMP, which holds the place of the
    window."""

    def __init__(self, ownerComp: containerCOMP, write: Callable[[str, Any], None], repaint: Callable[[], None],
                 mapper: Callable[[], OP], logger: Logger):
        self._comp, self._write, self._repaint, self._logger = ownerComp, write, repaint, logger
        self._resize = Resize(ownerComp, self._apply)
        self._place = Place(ownerComp, mapper)
        self._release = Release()

    @property
    def size(self) -> Size:
        return self._resize.size

    @property
    def held(self) -> bool:
        return self._release.held

    def changed(self) -> None:
        """The panel may have a new size (`screenw`, `screenh`)."""
        self._resize.changed()

    def open(self) -> None:
        self._place.open()
        self._resize.changed()

    def store(self) -> None:
        self._place.store()

    def painted(self, size: Size) -> None:
        """The page painted at `size` (device pixels, `link.size`)."""
        if self._release.painted(size, milliseconds()):
            self.look()

    def show(self, size: Size) -> None:
        """The size reaches `webrender`; looks wait for the page to show at it."""
        self._write("Resolution", size)
        if self._release.expect(size, milliseconds()):
            td.run("args[0].look()", self, delayFrames=1)

    def look(self) -> None:
        """Once per frame while the live page is not back: release, repaint, wait, or the end of the looks."""
        step = self._release.look(framed(self._render()), milliseconds())
        if step == "release":
            self._write("Held", False)
        elif step == "stalled":
            self._logger.warning("The browser of webrender shows no frame at %s: the held frame stays",
                                 self._release.expected)
        else:
            if step == "repaint":
                self._repaint()
            td.run("args[0].look()", self, delayFrames=1)

    def _apply(self, size: Size) -> None:
        """A resize settled at a new size: the held frame shows from this frame on, the size from the next."""
        self._place.store()
        if self.held:
            self.show(size)
            return
        if self._release.hold(framed(self._render())):
            self._comp.opex("cache_hold").asType(td.cacheTOP).par.activepulse.pulse()
        self._write("Held", True)
        td.run("args[0].show(args[1])", self, size, delayFrames=1)

    def _render(self) -> webrenderTOP:
        return self._comp.opex("webrender").asType(td.webrenderTOP)
