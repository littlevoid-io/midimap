"""Event traces of the core host (`core/host.py`) on the ports in memory: a `Player` builds a host from the setup of a
scenario (`scenarios.py`) and plays its inputs. Each input returns what it changed: device messages, messages to the
pages and to the panel, rows of the state table, par values, the store, the device status and clock, the preset
files and the map (`observer.py`). `record.py` writes the traces; `tests/test_mapper_traces.py` plays them again, on
CPython and in Pyodide."""
from __future__ import annotations

from pathlib import Path

from littlelib.midi.mapper.core import fields
from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.drops import Dropped
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.memory import (
    MemoryDevice,
    MemoryFiles,
    MemoryHistory,
    MemoryStore,
)
from littlelib.midi.mapper.core.memorysurface import MemorySurface
from littlelib.midi.mapper.core.messages import receive
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.core.presets import textCells
from littlelib.midi.mapper.core.profile import bindable, parseProfile
from littlelib.midi.mapper.core.registry import Registry
from littlelib.midi.mapper.core.rows import Row, toCells
from littlelib.midi.mapper.drivers.catalog import DRIVERS
from littlelib.midi.mapper.spec.observer import Json, Observer
from littlelib.midi.mapper.spec.scenarios import FRAME

PROFILES = Path(__file__).parents[1] / "profiles"
# No port set: the host finds them by name (`core/detection.py`).
AUTOMATIC = ("", "")
# The reported fields (`core/fields.py`) that are properties of the store; the others are its flags.
PROPERTIES = ("Page", "Layer", "Preset")


class Player(Observer):
    """A host of the `setup` of a scenario: `driver` (its profile is `profiles/<driver>.tsv`), the MIDI `ports` the
    host sees (`inputs`, `outputs`; none is set: the host finds them), `owners` (par values by owner path), `rows` (by
    `Row` field), `defaults` (the default rows of the profile first), store `flags`, and the `answer` of the device to
    its start (None: none). The host loads and starts the device; the answer comes one frame later. Each input is one
    frame of the host: its end tells the pages (`Surface.frame`)."""

    def __init__(self, setup: dict[str, Json]):
        super().__init__()
        self.profile = parseProfile(textCells((PROFILES / f"{setup['driver']}.tsv").read_text(encoding="utf-8")))
        self.controls = controls = bindable(self.profile)
        self.registry = Registry()
        for path, values in setup["owners"].items():
            self.registry.add(path, values)
        rows = (defaults(controls) if setup["defaults"] else []) + [Row(**row) for row in setup["rows"]]
        self.store = MemoryStore(toCells(rows), **setup["flags"])
        self.files, self.history, self.surface = MemoryFiles(), MemoryHistory(), MemorySurface()
        self.device = MemoryDevice(DRIVERS[setup["driver"]], choice=AUTOMATIC)
        self.device.inputs, self.device.outputs = setup["ports"]["inputs"], setup["ports"]["outputs"]
        self.host = Host(Ports(self.store, self.registry, self.registry, self.files, self.history, self.device,
                               self.surface))
        self._load(False)
        self.surface.end()
        if setup["answer"] is not None:
            self.device.advance(FRAME)
            self._midi(setup["answer"])
            self.surface.end()

    def play(self, step: dict[str, Json]) -> dict[str, Json]:
        """Applies one input, `{kind: value}`, ends the frame and returns what it changed (`observe`)."""
        ((kind, value),) = step.items()
        inputs = {"midi": self._midi, "panel": self._panel, "drop": self._drop, "history": self._history,
                  "follow": self._follow, "field": self._field, "act": self.host.act,
                  "relight": lambda _: self.host.relight(), "wait": self.device.advance, "load": self._load,
                  "reconnect": lambda _: self.host.reconnect()}
        inputs[kind](value)
        self.surface.end()
        return self.observe()

    def _load(self, restart: bool) -> None:
        """The profile and the map tables are read again; the device starts when `restart` or not ready."""
        self.host.load(self.profile, self.controls)
        self.host.connect(restart)

    def _midi(self, message: list[int]) -> None:
        """A device message, received now on the clock of the device."""
        self.host.receive(tuple(message), self.device.now())

    def _panel(self, message: Json) -> None:
        receive(self.host, message)

    def _drop(self, drop: dict[str, Json]) -> None:
        """Pars and operators (`owners`) dropped on the panel at (`u`, `v`); the page answers with `hit`."""
        handles = self.registry.find(drop["pars"])
        sources = [self.registry.owner(path) for path in drop["owners"]]
        self.host.drags.drop(Dropped([handles[name] for name in drop["pars"]], sources), drop["u"], drop["v"])

    def _history(self, action: str) -> None:
        """`undo` or `redo` of the host's undo stack."""
        if action == "undo":
            self.history.undo()
        else:
            self.history.redo()

    def _follow(self, path: str) -> None:
        """The operator `path` is selected in the network; a tick of the poll follows it."""
        self.registry.selected = next(owner for owner in self.registry.owners if owner.path == path)
        self.host.poll()

    def _field(self, field: list[Json]) -> None:
        """`[name, value]`: the program of the host set the field `name` of the store (TouchDesigner: a par set by
        hand) and reports it."""
        name, value = field
        if name in PROPERTIES:
            setattr(self.store, name.lower(), value)
        else:
            self.store.flags[name] = value
        fields.changed(self.host, name)
