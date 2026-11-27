"""A clock in memory for the ports in memory (`memory.py`): the `now` and `later` of the `Device` port, advanced by
hand, the same on every run."""
from __future__ import annotations

from collections.abc import Callable


class Clock:
    """`time` in seconds; `advance` moves it and makes the calls of `later` that are due, in the order they were
    asked for."""

    def __init__(self) -> None:
        self.time = 0.0
        self.timers: list[tuple[float, Callable[[], None]]] = []

    def later(self, seconds: float, call: Callable[[], None]) -> None:
        self.timers.append((self.time + seconds, call))

    def now(self) -> float:
        return self.time

    def advance(self, seconds: float) -> None:
        self.time += seconds
        while due := [timer for timer in self.timers if timer[0] <= self.time]:
            self.timers.remove(due[0])
            due[0][1]()
