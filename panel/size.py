"""The size of the panel COMP and of the page in `webrender`. The page renders at the pixel size of the panel
(`PanelCOMP.width`, `height`): `webrender` reads it from `Resolution` of `PanelExt`. While the panel is resized
(`screenw`, `screenh` of `panelexec_panel`) a new size is applied at most every `THROTTLE` ms, and once more after the
last change (`Pace`). The panel opens at `Panelwidth` x `Panelheight` of the mapper."""
from __future__ import annotations

import math
import time
from collections.abc import Callable

import littlelib.td as td

Size = tuple[int, int]
# The least time between two sizes handed to the browser while the panel is resized, in ms. Each one lays the page
# out and allocates the texture again; 0 hands it every change (at the end of its frame).
THROTTLE = 100
# The size of the page in pixels: a panel folded to nothing keeps a page; a huge one stays within a texture.
MINIMUM = 16
MAXIMUM = 8192


def clamp(width: float, height: float) -> Size:
    """The size of the page for a panel of `width` x `height` pixels."""
    return min(MAXIMUM, max(MINIMUM, round(width))), min(MAXIMUM, max(MINIMUM, round(height)))


class Pace:
    """When a size is applied: at most every `interval` ms while sizes change, and once after the last change. A change
    while an apply waits adds none: the apply reads the size when it runs."""

    def __init__(self, interval: float):
        self._interval = interval
        self._applied = -math.inf
        self._waiting = False

    def wait(self, now: float) -> float | None:
        """A size changed at `now` (ms): the ms until the apply; None while one waits."""
        if self._waiting:
            return None
        self._waiting = True
        return max(0.0, self._interval - (now - self._applied))

    def applied(self, now: float) -> None:
        self._waiting = False
        self._applied = now


class Resize:
    """`apply` hands `PanelExt` the size the page renders at; `size` is the last one handed."""

    def __init__(self, ownerComp: containerCOMP, apply: Callable[[Size], None]):
        self._comp, self._apply = ownerComp, apply
        self._pace = Pace(THROTTLE)
        self.size = self.measure()

    def measure(self) -> Size:
        """The size of the panel in pixels, clamped."""
        return clamp(self._comp.width, self._comp.height)

    def changed(self) -> None:
        """The panel may have a new size: it is applied when `Pace` allows, at the end of a frame (the layout of the
        panel is done by then)."""
        wait = self._pace.wait(_now())
        if wait is not None:
            td.run("args[0].settle()", self, endFrame=True, delayMilliSeconds=math.ceil(wait), wallTime=True)

    def settle(self) -> None:
        self._pace.applied(_now())
        size = self.measure()
        if size != self.size:
            self.size = size
            self._apply(size)

    def open(self, size: Size) -> None:
        """Opens the viewer of the panel. A closed one opens at `size`, in panel units; an open one comes to the front
        at the size it has."""
        comp = self._comp
        if not comp.panel.winopen.val:
            comp.par.w.val, comp.par.h.val = size
        comp.openViewer()
        self.changed()


def _now() -> float:
    return time.monotonic() * 1000
