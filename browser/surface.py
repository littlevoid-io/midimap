"""The surface of the browser host (`core/surface.py`): messages to the panel go to the outbox. The tables are not kept:
the core host reads its own (`core/tells.py`). A frame is one of the worker runtime: `frame` asks it for the end of
the current one, the input `frame` ends it."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from littlelib.midi.mapper.browser.device import Out
    from littlelib.midi.mapper.core.params import Binding
    from littlelib.midi.mapper.core.protocol import ToPage


class BrowserSurface:
    """`page`: a message to every page; `panel`: to the page of the panel alone. The page has one panel: it shows
    both."""

    def __init__(self, outbox: list[Out]):
        self._outbox = outbox
        self._frames: list[Callable[[], None]] = []

    def bound(self, pages: list[list[Binding]], page: int) -> None:
        """Nothing: the pages get the bindings from the core host."""

    def shown(self, cells: list[list[str]]) -> None:
        """Nothing: the pages get the state from the core host."""

    def send(self, message: ToPage) -> None:
        self._outbox.append({"kind": "page", "message": message})

    def sendPanel(self, message: ToPage) -> None:
        self._outbox.append({"kind": "panel", "message": message})

    def frame(self, call: Callable[[], None]) -> None:
        """The first call of a frame asks the runtime for its end."""
        if not self._frames:
            self._outbox.append({"kind": "frame"})
        self._frames.append(call)

    def end(self) -> None:
        """The frame ended: the calls of `frame` so far."""
        while self._frames:
            self._frames.pop(0)()
