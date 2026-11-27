"""The mouse over the panel COMP, for the page in `webrender` (`interactMouse`); the right button is a right click
(`menu`). The moves of a held left button also reach the page as `pointer` messages: the panel tracks them beyond its edges, the page gets no point
outside it. In `perform` they reach it only so (`docs/protocol.md`). `pointer` and `keys` go to that page only, not to
the pages of other machines."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.midi.mapper.base.td as td

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import ToPage

Point = tuple[float, float]


class Mouse:
    """`send` hands a message to the page of `webrender`; `performing` tells whether the mapper is in `perform`."""

    def __init__(self, ownerComp: COMP, send: Callable[[ToPage], None], performing: Callable[[], bool]):
        self._comp, self._send, self._performing = ownerComp, send, performing
        # Ctrl and Shift as the page knows them.
        self._keys = (False, False)
        # The last mouse the page got (`interactMouse`): its point and whether the left button was held.
        self._mouse: tuple[Point, bool] = ((0.0, 1.0), False)
        # The cursor of the last `pointer` message.
        self._cursor: Point | None = None

    def mouse(self, inside: Point, cursor: Point, held: bool, ctrl: bool = False, shift: bool = False) -> None:
        """The mouse moved or its left button changed: `inside`, the point on the panel (held at its edge), `cursor`,
        the point beyond it while the button is held. A held drag sends `cursor` (`pointer`): a drive in `edit` takes
        it, the other drags of `edit` take `inside`. In `perform` a held drag moves by `cursor` only and is released
        where it was pressed, so the page sees no move to the edge. `ctrl` and `shift`: the keys held with it, sent to
        the page when they change (the panel passes it no keys)."""
        self._tell(ctrl, shift)
        pressed, performing = self._mouse[1], self._performing()
        if pressed and held:
            self._point(cursor)
        else:
            self._cursor = None
        if pressed and performing:
            if held:
                return
            self._interact(self._mouse[0], False)
        self._interact(inside, held)

    def wheel(self, amount: int) -> None:
        """The mouse wheel turned over the panel: the page gets it at the last point of the mouse."""
        point, held = self._mouse
        self._render().interactMouse(*point, left=held, wheel=amount)

    def menu(self, inside: Point) -> None:
        """The right button was pressed at `inside`: the page gets a right click there, which opens the menu of the
        control under it in `edit` (`ActionMenu`); the left button stays as it is."""
        self._render().interactMouse(*inside, left=self._mouse[1], rightClick=1)

    def _tell(self, ctrl: bool, shift: bool) -> None:
        if (ctrl, shift) != self._keys:
            self._keys = (ctrl, shift)
            self._send({"type": "keys", "ctrl": ctrl, "shift": shift})

    def _point(self, cursor: Point) -> None:
        if cursor != self._cursor:
            self._cursor = cursor
            self._send({"type": "pointer", "u": cursor[0], "v": cursor[1]})

    def _interact(self, point: Point, held: bool) -> None:
        """Passes the mouse to the page, unless it is the mouse it has."""
        if (point, held) != self._mouse:
            self._mouse = (point, held)
            self._render().interactMouse(*point, left=held)

    def _render(self) -> webrenderTOP:
        return self._comp.opex("webrender").asType(td.webrenderTOP)
