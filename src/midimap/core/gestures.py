"""Value writes of control input as undo steps of a `History`, one per gesture
(`docs/dev/architecture.md#write-path`)."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

from midimap.core.events import Result, Write

if TYPE_CHECKING:
    from midimap.core.live import Live

# The toggle of the store that turns the steps on.
FLAG = "Undovalues"
# Seconds without a write that end a gesture, and the seconds a gesture lasts at most.
GAP = 1.0
SPAN = 3.0
# Styles whose value does not stay: no step.
PASSING = ("pulse", "momentary")
Run = Callable[[list[Result]], list[str]]


@dataclass
class Step:
    """The values of the targets a gesture wrote, before it and after its last write; when it started and wrote last."""

    before: dict[str, float]
    after: dict[str, float]
    start: float
    last: float


class Gestures:
    """`run` applies the results of control input through `apply` (`Host._run`). While `Undovalues` is on, the values
    they change are one undo step per gesture: the writes of the same targets less than `GAP` apart, over `SPAN` at
    most. Other targets have their own gesture. An undo, a redo and `close` (an action) end every gesture. A step
    writes through `apply`: targets of the current map only."""

    def __init__(self, live: Live, apply: Run):
        self._live = live
        self._apply = apply
        # The gestures that may go on, by their targets.
        self._steps: dict[tuple[str, ...], Step] = {}

    def run(self, results: list[Result]) -> list[str]:
        if not self._live.ports.store.flag(FLAG):
            return self._apply(results)
        before = self._values(result.target for result in results if isinstance(result, Write))
        skipped = self._apply(results)
        self._record(before, self._values(before))
        return skipped

    def close(self) -> None:
        self._steps.clear()

    def _values(self, targets: Iterable[str]) -> dict[str, float]:
        """The value of each of `targets` that is found, valid and keeps a value."""
        mapping = self._live.map
        kept = [name for name in targets if name in mapping.found and mapping.targets.valid(mapping.found[name])]
        return {name: mapping.targets.read(mapping.found[name]) for name in kept
                if name not in mapping.params or mapping.params[name].style not in PASSING}

    def _record(self, before: dict[str, float], after: dict[str, float]) -> None:
        """Adds the values to the gesture of their targets; a change without one that goes on starts one, as a new
        step."""
        now = self._live.ports.device.now()
        step = self._steps.get(tuple(after))
        if step is None or now - step.last >= GAP or now - step.start >= SPAN:
            changed = [name for name, value in after.items() if before[name] != value]
            if not changed:
                return
            step = self._steps[tuple(after)] = Step(before, {}, now, now)
            self._live.ports.history.record(f"Set {' '.join(changed)}", partial(self._restore, step))
        step.after, step.last = after, now

    def _restore(self, step: Step, isUndo: bool) -> None:
        self.close()
        if self._live.ports.history.live():
            self._apply([Write(name, value) for name, value in (step.before if isUndo else step.after).items()])
