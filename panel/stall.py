"""Workaround for a stall of the browser of the Web Render TOP (TouchDesigner 2025.33230, CEF): after the user drags
the edge of the panel's window, the browser can stop at an earlier size. The page keeps its old `innerWidth`, the TOP
stays black and stops cooking, until the pointer moves over it; cooking the TOP or setting its resolution again does
not help (measured 2026-11-24). So after a size is applied the host waits for the page to report that size
(`link.size`); while it is missing it moves the page's pointer one pixel aside and back, one move per look, at a
bounded rate for a bounded time, then logs one warning."""
from __future__ import annotations

from collections.abc import Callable
from logging import Logger
from typing import Literal

import littlelib.td as td

Size = tuple[int, int]
Point = tuple[float, float]
Step = Literal["painted", "nudge", "stalled"]
# The first look after a size is applied, in ms: the TOP is black for about 4 frames after a resolution change.
WAIT = 150
# The time between two nudges, in ms, and their number: about 2 s in all.
INTERVAL = 50
TRIES = 40


def near(size: Size, expected: Size) -> bool:
    """The page painted at `expected`: device pixels from CSS pixels may round 1 px apart."""
    return all(abs(side - want) <= 1 for side, want in zip(size, expected, strict=True))


def beside(point: Point, width: int) -> Point:
    """The point one pixel beside `point` (u, v of a page `width` pixels wide): the browser takes integer pixels, so
    a smaller move is no move. Beside the rest point (top left) is the next pixel of the top row, which holds nothing."""
    u, v = point
    step = 1 / width
    return u + step if u + step <= 1 else u - step, v


class Stall:
    """Whether the page painted at the size expected of it, and what to do at each look."""

    def __init__(self, tries: int):
        self._tries = tries
        self._left = 0
        self._looking = False
        self.expected: Size | None = None

    def expect(self, size: Size) -> bool:
        """`size` was applied: True when looks must start (none run yet)."""
        self.expected, self._left = size, self._tries
        started = not self._looking
        self._looking = True
        return started

    def painted(self, size: Size) -> bool:
        """The page reports `size`: True when it is the size expected, which is then met."""
        if self.expected is None or not near(size, self.expected):
            return False
        self.expected = None
        return True

    def look(self) -> Step:
        """A look: the size was painted (looks end), a nudge and another look, or the tries are used up (looks end)."""
        if self.expected is not None and self._left:
            self._left -= 1
            return "nudge"
        self._looking = False
        return "painted" if self.expected is None else "stalled"


class Wake:
    """`render`: the Web Render TOP; `mouse`: the point the page last got from the panel and whether its left button
    is held (no nudge then: the user moves the pointer)."""

    def __init__(self, render: Callable[[], webrenderTOP], mouse: Callable[[], tuple[Point, bool]], logger: Logger):
        self._render, self._mouse, self._logger = render, mouse, logger
        self._stall = Stall(TRIES)
        # The page's pointer is one pixel beside the panel's.
        self._aside = False

    def expect(self, size: Size) -> None:
        if self._stall.expect(size):
            td.run("args[0].look()", self, delayMilliSeconds=WAIT, wallTime=True)

    def painted(self, size: Size) -> bool:
        return self._stall.painted(size)

    def look(self) -> None:
        expected, step = self._stall.expected, self._stall.look()
        if step == "nudge" and expected is not None:
            self._nudge(expected[0], not self._aside)
            td.run("args[0].look()", self, delayMilliSeconds=INTERVAL, wallTime=True)
            return
        self._nudge(0, False)
        if step == "stalled":
            self._logger.warning("The browser of webrender did not paint at %dx%d: move the pointer over the panel",
                                 *(expected or (0, 0)))

    def _nudge(self, width: int, aside: bool) -> None:
        """Moves the page's pointer one pixel aside of the panel's pointer, or back onto it. Not while the left button
        is held, nor back when it is not aside."""
        point, held = self._mouse()
        if held or aside == self._aside:
            return
        self._aside = aside
        self._render().interactMouse(*(beside(point, width) if aside else point))
