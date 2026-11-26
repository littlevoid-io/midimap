"""What an input of an event trace changed (`trace.py`): device messages, messages to the pages and to the panel,
rows of the state table, par values, the store, the device status, clock and the ports open, the preset files and the
map."""
from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.memory import (
        MemoryDevice,
        MemoryFiles,
        MemoryStore,
    )
    from littlelib.midi.mapper.core.memorysurface import MemorySurface
    from littlelib.midi.mapper.core.registry import Registry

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


class Observer:
    """`observe` returns what changed on the ports in memory since its last call. The ports are set by `Player`."""

    registry: Registry
    store: MemoryStore
    files: MemoryFiles
    device: MemoryDevice
    surface: MemorySurface

    def __init__(self) -> None:
        self._seen: dict[str, dict[str, Json]] = {}
        self._table: list[list[str]] = []
        self._counts = (0, 0, 0)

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
            "status": {"status": self.device.status, "time": self.device.time, "ports": self.device.ports},
            "files": self.files.texts,
        })
