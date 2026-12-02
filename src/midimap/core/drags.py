"""Items dragged over the panel and dropped on it, as handles of the ports (`Dropped`). The page finds the control at
a point (`locate`, answered by `hit`) and marks what a drop there does (`hover`, `leave`)."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from midimap.core.drops import Dropped
    from midimap.core.protocol import Drop, Hit, ToPage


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
        # 1 while Alt is held, 2 with Shift too, else 0 (`Dropped.alternate`).
        self.alternate = 0

    def drop(self, found: Dropped | None, u: float, v: float) -> None:
        """Asks the page for the control at (u, v) of the panel; its `hit` answer binds the dropped pars and maps the
        dropped operators there (`landed`). Nothing for None: no pars or operators were dropped."""
        if found is None:
            return
        self._drop += 1
        self._drops = {self._drop: found._replace(alternate=self.alternate)}
        self._send({"type": "locate", "id": self._drop, "u": u, "v": v})

    def landed(self, hit: Hit) -> tuple[Drop, Dropped | None]:
        """The drop a `hit` answers, and its items (None: not the last drop, or answered before)."""
        drop: Drop = {"type": "drop", "control": hit["control"], "insert": hit["insert"]}
        return drop, self._drops.pop(hit["id"], None)

    def hover(self, found: Dropped | None) -> bool:
        """Items are dragged over the panel (None: no longer, or no pars or operators). True when a drop of them does
        something."""
        self.hovered = None if found is None else found._replace(alternate=self.alternate)
        if self.hovered is None:
            self._send({"type": "leave"})
        return self.hovered is not None

    def switch(self, alternate: int) -> None:
        """Alt or Shift went down or up (`Dropped.alternate`): what is dragged over the panel and what is dropped
        next follow it."""
        self.alternate = alternate
        if self.hovered is not None:
            self.hovered = self.hovered._replace(alternate=alternate)

    def point(self, u: float, v: float) -> None:
        """The cursor of a drag over the panel: the page marks what a drop there does. Pars insert; operators, a
        page (`alternate`) and a drop that is refused (`refusal`) do not."""
        if self.hovered is None:
            return
        grouped = bool(self.hovered.sources) or self.hovered.alternate
        insert = not grouped and not self._refusal(self.hovered)
        self._send({"type": "hover", "u": u, "v": v, "insert": insert})
