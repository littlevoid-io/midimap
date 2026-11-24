"""When the held frame of the panel gives way to the live page again, with a workaround for stalls of the browser of
the Web Render TOP (TouchDesigner 2025.33230, CEF), both measured 2026-11-24 after a user drag of the window edge:
- the page stays at an earlier size (old `innerWidth`) and the TOP stays black and stops cooking;
- the page reports the new size, but the TOP stays without a frame (alpha 0) for seconds.
Cooking the TOP or setting its resolution again does not end either; damage to the page does (a repaint, `link.repaint`;
pointer moves only when they changed a hover). So the live page shows only once the page reported the size applied
and the TOP holds a frame (`framed`). Until then the host looks once per frame, asks the page to repaint at a bounded
rate after a first wait, and gives up after a limit with one warning; the held frame stays up."""
from __future__ import annotations

from typing import Literal

Size = tuple[int, int]
Step = Literal["release", "repaint", "wait", "stalled"]
# In ms: the first repaint request after a size is applied (the TOP is black for about 4 frames after a resolution
# change), the time between two requests, the time after which looks end.
WAIT = 100
INTERVAL = 100
LIMIT = 3000
# Points (u, v) where a frame of the page must show: the page is opaque, a texture without a frame has alpha 0.
POINTS = ((0.5, 0.5), (0.02, 0.98))


def near(size: Size, expected: Size) -> bool:
    """The page painted at `expected`: device pixels from CSS pixels may round 1 px apart."""
    return all(abs(side - want) <= 1 for side, want in zip(size, expected, strict=True))


def framed(render: webrenderTOP) -> bool:
    """The Web Render TOP holds a frame of the page. `sample` of a TOP that is not dirty cooks nothing."""
    return all(render.sample(u=u, v=v)[3] > 0 for u, v in POINTS)


class Release:
    """Whether the held frame shows, and what each look does. Times in ms."""

    def __init__(self) -> None:
        self.held = False
        self.expected: Size | None = None
        self._reported = False
        self._looking = False
        # When looks began and when the page was last asked to repaint.
        self._since = self._asked = 0.0

    def hold(self, live: bool) -> bool:
        """A new size is applied: the held frame shows from now on. True when the live frame is taken first: not
        while one is held, nor from a texture without a frame (`live` False), which keeps the frame held before."""
        taken = not self.held and live
        self.held = True
        return taken

    def expect(self, size: Size, now: float) -> bool:
        """`size` reached the TOP: its bounds count from now. True when looks must start."""
        self.expected, self._reported = size, False
        started = self._start(now)
        self._since = self._asked = now
        return started

    def painted(self, size: Size, now: float) -> bool:
        """The page reports `size`: True when looks must start again (they had ended at the limit)."""
        if self.expected is None or not near(size, self.expected):
            return False
        self._reported = True
        return self._start(now)

    def look(self, live: bool, now: float) -> Step:
        """A look, `live`: the TOP holds a frame. Release when the size was reported and the frame is there; else ask
        for a repaint after `WAIT`, every `INTERVAL`; end at `LIMIT` (stalled), with the held frame still up."""
        if self._reported and live:
            self.held, self.expected, self._looking = False, None, False
            return "release"
        if now - self._since >= LIMIT:
            self._looking = False
            return "stalled"
        if now - self._since >= WAIT and now - self._asked >= INTERVAL:
            self._asked = now
            return "repaint"
        return "wait"

    def _start(self, now: float) -> bool:
        started = not self._looking
        if started:
            self._since, self._asked, self._looking = now, now, True
        return started
