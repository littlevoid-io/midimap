"""The `Surface` port in memory (`surface.py`), for the tests and the event traces."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable

    from littlelib.midi.mapper.core.params import Binding
    from littlelib.midi.mapper.core.protocol import ToPage


class MemorySurface:
    """`Surface`: `binds` holds the bindings of each bind; `cells` the last state table; `messages` what every page
    got, `panel` what the page of the panel got alone; `end` ends the frame: the calls of `frame` so far."""

    def __init__(self) -> None:
        self.binds: list[list[list[Binding]]] = []
        self.cells: list[list[str]] = []
        self.messages: list[ToPage] = []
        self.panel: list[ToPage] = []
        self.frames: list[Callable[[], None]] = []

    def bound(self, pages: list[list[Binding]], page: int) -> None:
        self.binds.append(pages)

    def shown(self, cells: list[list[str]]) -> None:
        self.cells = cells

    def send(self, message: ToPage) -> None:
        self.messages.append(message)

    def sendPanel(self, message: ToPage) -> None:
        self.panel.append(message)

    def frame(self, call: Callable[[], None]) -> None:
        self.frames.append(call)

    def end(self) -> None:
        while self.frames:
            self.frames.pop(0)()
