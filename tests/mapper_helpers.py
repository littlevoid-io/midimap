"""Helpers of the mapper tests: the files of `midi/mapper`, and short constructors."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from littlelib.midi.mapper.core.events import Action, Input, Result, State, Write
from littlelib.midi.mapper.core.layers import stepped
from littlelib.midi.mapper.core.params import Binding
from littlelib.midi.mapper.core.profile import Control, bindable, parseProfile
from littlelib.midi.mapper.core.session import Session
from littlelib.midi.mapper.core.spec import LINEAR, STEPS

MAPPER = Path(__file__).parents[1] / "midi" / "mapper"


def table(path: Path) -> list[list[str]]:
    return [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()]


def lcxl3() -> list[Control]:
    """The controls of the XL3 profile that take bindings."""
    return bindable(parseProfile(table(MAPPER / "profiles" / "lcxl3.tsv")))


def vectors(kind: str) -> list[dict[str, Any]]:
    """The cases of one kind (`spec/vectors/<kind>.json`), shared with the web port."""
    return json.loads((MAPPER / "spec" / "vectors" / f"{kind}.json").read_text(encoding="utf-8"))


def binding(control: str = "k1", target: str = "a:X", mode: str = "range", low: float = 0.0, high: float = 1.0,
            curve: str = LINEAR, stepped: bool = False, options: tuple[str, ...] = (), group: str = "",
            color: str | None = None, auto: bool = False, style: str = "float") -> Binding:
    return Binding(control, target, mode, low, high, curve, target, color, stepped, options, group, auto, style=style)


class Host:
    """Parameter values of a host; applies the writes and the layer steps of a session like the TD COMP does. `layer`
    is the current layer (`Layer`) of a map with `layers` layers."""

    def __init__(self, bindings: list[Binding], **values: float):
        self.values = {f"a:{name}": value for name, value in values.items()}
        self.layer, self.layers = 1, 2
        self.session = Session(lcxl3())
        self.session.bind(bindings)

    def read(self, target: str) -> float:
        return self.values[target]

    def send(self, control: str, value: float, relative: bool = False) -> list[Result]:
        return self._applied(self.session.input(Input(control, value, relative), self.read))

    def drive(self, control: str, value: float) -> list[Result]:
        """A control input from the page."""
        return self._applied(self.session.drive(Input(control, value), self.read))

    def _applied(self, results: list[Result]) -> list[Result]:
        self.values.update({result.target: result.value for result in results if isinstance(result, Write)})
        for result in results:
            if isinstance(result, Action) and result.name in STEPS:
                self.layer = stepped(self.layer, STEPS[result.name], self.layers)
        return results

    def pick(self, layer: int) -> None:
        """A pick on the panel (`Rows.pick`)."""
        self.session.holds.pick()
        self.layer = layer

    def shown(self) -> int:
        """The layer shown (`Rows.layer`)."""
        return self.session.holds.shown(self.layer, self.layers + 1)

    def state(self, control: str) -> State:
        return next(state for state in self.session.states(self.read) if state.control == control)
