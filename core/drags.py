"""Items dragged over the panel and dropped on it, as handles of the ports (`Dropped`). The page finds the control at
a point (`locate`, answered by `hit`) and marks what a drop there does (`hover`, `leave`)."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.drops import Dropped
    from littlelib.midi.mapper.core.protocol import Drop, Hit, ToPage


class Drags:
    """`send` hands a message to the page of the panel (its geometry answers); `refusal` tells why a drop binds
    nothing (`drops.refusal`)."""

    def __init__(self, send: Callable[[ToPage], None], refusal: Callable[[Dropped], str]):
        self._send = send
        self._refusal = refusal
        # What was dropped last, by the id of its hit test.
        self._drops: dict[int, Dropped] = {}
        self._drop = 0
        # What is dragged over the panel.
        self.hovered: Dropped | None = None

    def drop(self, found: Dropped | None, u: float, v: float) -> None:
        """Asks the page for the control at (u, v) of the panel; its `hit` answer binds the dropped pars and maps the
        dropped operators there (`landed`). Nothing for None: no pars or operators were dropped."""
        if found is None:
            return
        self._drop += 1
        self._drops = {self._drop: found}
        self._send({"type": "locate", "id": self._drop, "u": u, "v": v})

    def landed(self, hit: Hit) -> tuple[Drop, Dropped | None]:
        """The drop a `hit` answers, and its items (None: not the last drop, or answered before)."""
        drop: Drop = {"type": "drop", "control": hit["control"], "insert": hit["insert"]}
        return drop, self._drops.pop(hit["id"], None)

    def hover(self, found: Dropped | None) -> bool:
        """Items are dragged over the panel (None: no longer, or no pars or operators). True when a drop of them does
        something."""
        self.hovered = found
        if self.hovered is None:
            self._send({"type": "leave"})
        return self.hovered is not None

    def point(self, u: float, v: float) -> None:
        """The cursor of a drag over the panel: the page marks what a drop there does. Pars insert; operators and a
        drop that is refused (`refusal`) do not."""
        if self.hovered is None:
            return
        insert = not self.hovered.sources and not self._refusal(self.hovered)
        self._send({"type": "hover", "u": u, "v": v, "insert": insert})
