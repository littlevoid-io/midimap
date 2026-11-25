"""Event traces of the core host (`core/host.py`) on the ports in memory: a `Player` builds a host from the setup of a
scenario (`scenarios.py`) and plays its inputs. Each input returns what it changed: device messages, messages to the
pages and to the panel, rows of the state table, par values, the map, the store and the preset files. `record.py`
writes the traces; `tests/test_mapper_traces.py` plays them again, on CPython and in Pyodide."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from littlelib.midi.mapper.core.defaults import defaults
from littlelib.midi.mapper.core.drops import Dropped
from littlelib.midi.mapper.core.events import Input
from littlelib.midi.mapper.core.host import Host
from littlelib.midi.mapper.core.memory import (
    MemoryDevice,
    MemoryFiles,
    MemoryHistory,
    MemoryStore,
    MemorySurface,
)
from littlelib.midi.mapper.core.messages import receive
from littlelib.midi.mapper.core.ports import Ports
from littlelib.midi.mapper.core.presets import textCells
from littlelib.midi.mapper.core.profile import bindable, parseProfile
from littlelib.midi.mapper.core.registry import Registry
from littlelib.midi.mapper.core.rows import Row, toCells
from littlelib.midi.mapper.drivers.catalog import DRIVERS

PROFILES = Path(__file__).parents[1] / "profiles"
# The fields of the store a step reports when they change.
FIELDS = ("page", "pages", "layer", "preset", "mode", "selected")

# A value as JSON holds it: tuples become lists.
Json = Any


def plain(value: object) -> Json:
    return json.loads(json.dumps(value))


def changed(previous: dict[str, Json], current: dict[str, Json]) -> dict[str, Json]:
    """The entries of `current` that differ from `previous`; None for an entry that is gone."""
    gone = {key: None for key in previous if key not in current}
    return {key: value for key, value in current.items() if previous.get(key) != value} | gone


class Player:
    """A host of the `setup` of a scenario: `driver` (its profile is `profiles/<driver>.tsv`), `owners` (par values by
    owner path), `rows` (by `Row` field), `defaults` (the default rows of the profile first) and store `flags`."""

    def __init__(self, setup: dict[str, Json]):
        profile = parseProfile(textCells((PROFILES / f"{setup['driver']}.tsv").read_text(encoding="utf-8")))
        controls = bindable(profile)
        self.registry = Registry()
        for path, values in setup["owners"].items():
            self.registry.add(path, values)
        rows = (defaults(controls) if setup["defaults"] else []) + [Row(**fields) for fields in setup["rows"]]
        self.store = MemoryStore(toCells(rows), **setup["flags"])
        self.files, self.history = MemoryFiles(), MemoryHistory()
        self.device, self.surface = MemoryDevice(DRIVERS[setup["driver"]]), MemorySurface()
        self.host = Host(Ports(self.store, self.registry, self.registry, self.files, self.history, self.device,
                               self.surface))
        self.host.map.load(controls)
        self.host.take(profile, controls)
        self.host.bind()
        self._seen: dict[str, dict[str, Json]] = {}
        self._table: list[list[str]] = []
        self._counts = (0, 0, 0)

    def play(self, step: dict[str, Json]) -> dict[str, Json]:
        """Applies one input, `{kind: value}`, and returns what it changed (`observe`). A changed `Page` binds the
        page again, as `parexec_mapper` does in TouchDesigner: `core` leaves that to the host (a changed layer binds
        in `Host.flush`)."""
        ((kind, value),) = step.items()
        inputs = {"midi": self._midi, "panel": self._panel, "drop": self._drop, "history": self._history,
                  "follow": self._follow}
        page = self.store.page
        inputs[kind](value)
        if self.store.page != page:
            self.host.bind()
        return self.observe()

    def observe(self) -> dict[str, Json]:
        """What changed since the last call, by kind; kinds without a change are left out. `map`: the whole table."""
        device, pages, panel = self._counts
        self._counts = (len(self.device.sent), len(self.surface.messages), len(self.surface.panel))
        found: dict[str, Json] = {"device": self.device.sent[device:], "pages": self.surface.messages[pages:],
                                  "panel": self.surface.panel[panel:]}
        for kind, current in self._state().items():
            found[kind] = changed(self._seen.get(kind, {}), current)
            self._seen[kind] = current
        table, self._table = self._table, plain(self.store.table)
        found["map"] = self._table if self._table != table else []
        return {kind: value for kind, value in plain(found).items() if value}

    def _state(self) -> dict[str, dict[str, Json]]:
        pars = [par for owner in self.registry.owners for par in owner.pars.values()]
        names = self.registry.names(pars)
        return plain({
            "cells": {line[0]: line for line in self.surface.cells},
            "values": {name: par.value for name, par in zip(names, pars, strict=True) if name},
            "store": {field: getattr(self.store, field) for field in FIELDS},
            "files": self.files.texts,
        })

    def _midi(self, message: list[int]) -> None:
        """A device message, decoded by the driver in use; a report changes nothing in memory."""
        event = self.host.decode(tuple(message))
        if isinstance(event, Input):
            self.host.input(event)

    def _panel(self, message: Json) -> None:
        receive(self.host, message)

    def _drop(self, drop: dict[str, Json]) -> None:
        """Pars dropped on the panel at (`u`, `v`); the page answers with `hit`."""
        handles = self.registry.find(drop["pars"])
        self.host.drags.drop(Dropped([handles[name] for name in drop["pars"]], []), drop["u"], drop["v"])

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
