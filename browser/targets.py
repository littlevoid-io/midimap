"""Targets and their owners in the browser host (`core/ports.py`: `Targets`, `Owners`): the registry in memory
(`core/registry.py`) holds what the adapters of the page describe (`Param` of `web/src/host/adapter.ts`): their params,
values and the active owner, which Follow follows. Target `<owner>:<name>`, owner `<panel>` or `<panel>/<folder>`.
Writes of the host are kept for the page (`written`)."""
from __future__ import annotations

from typing import Any, cast

from littlelib.midi.mapper.core.actions import PARAMETER
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.registry import Owner, Parameter, Registry
from littlelib.midi.mapper.core.spec import STYLES

# A param of the page: `id`, `label`, `style`, `value`; `low`, `high` (`float`, `int`), `options` (`menu`), `group`;
# `action` (a pulse that is an action of its source, `Adapter.actions`).
Described = dict[str, Any]


def shape(param: Described) -> Param:
    """How the mapping sees a param, as TouchDesigner describes a par (`comp/targets.py`): a menu ranges over its
    options, a toggle, pulse or momentary over 0..1. Raises ValueError on a style that is none of `STYLES`."""
    style, label, group = param["style"], param["label"], param.get("group", "")
    if style not in STYLES:
        raise ValueError(f"target {param['id']}: style {style!r} is none of {', '.join(STYLES)}")
    if style == "menu":
        options = tuple(param.get("options", ()))
        return Param("", label, style, 0.0, float(max(len(options) - 1, 0)), options, group)
    if style in ("toggle", "pulse", "momentary"):
        return Param("", label, style, group=group, action=bool(param.get("action", False)))
    return Param("", label, style, float(param.get("low", 0.0)), float(param.get("high", 1.0)), group=group)


def split(target: str) -> tuple[str, str]:
    """The owner and the name of a target. Raises ValueError without either."""
    owner, _, name = target.rpartition(PARAMETER)
    if not owner or not name:
        raise ValueError(f"target {target!r} is not <owner>:<name>")
    return owner, name


def folders(paths: list[str]) -> list[str]:
    """`paths` (owners `<panel>/<folder>`) with the folders around them, each before the first path inside it."""
    found: dict[str, None] = {}
    for path in paths:
        parts = path.split("/")
        for end in range(1, len(parts) + 1):
            found.setdefault("/".join(parts[:end]))
    return list(found)


class BrowserTargets(Registry):
    """`written`: the values the host wrote since the bridge last took them, by target."""

    def __init__(self) -> None:
        super().__init__()
        self.written: dict[str, float] = {}

    def update(self, params: list[Described]) -> None:
        """Takes the params of the page, in its order: a par keeps its handle while its target stays. Each folder around
        an owner of params is an owner too, before the first one inside it (Follow maps it, `nested`); an owner with
        neither params nor folders of params inside it is gone, also as the active owner."""
        previous = {owner.path: owner for owner in self.owners}
        pars: dict[str, dict[str, Parameter]] = {}
        for param in params:
            path, name = split(param["id"])
            owner = previous.get(path) or previous.setdefault(path, Owner(path))
            par = owner.pars.get(name) or Parameter(owner, name)
            par.shape, par.value = shape(param), float(param["value"])
            pars.setdefault(path, {})[name] = par
        paths = folders(list(pars))
        for path in paths:
            previous.setdefault(path, Owner(path)).pars = pars.get(path, {})
        self.owners = [previous[path] for path in paths]
        if self.selected not in self.owners:
            self.selected = None

    def set(self, values: dict[str, float]) -> None:
        """Values the page changed (its user or its program); not kept as `written`."""
        for name, handle in self.find(values).items():
            cast("Parameter", handle).value = float(values[name])

    def nested(self, owner: object) -> list[object]:
        """The folders inside the folder `owner`, in panel order, as a drag of it carries them (`folderOwners` of
        `web/src/adapters/rows.ts`)."""
        path = cast("Owner", owner).path
        return [found for found in self.owners if found.path.startswith(f"{path}/")]

    def follow(self, key: str | None) -> None:
        """The active owner of the page (`Owners.current`); None or a missing one: none."""
        self.selected = next((owner for owner in self.owners if owner.path == key), None)

    def write(self, handle: object, value: float) -> bool:
        if not super().write(handle, value):
            return False
        par = cast("Parameter", handle)
        style = "float" if par.shape is None else par.shape.style
        self.written[f"{par.owner.path}{PARAMETER}{par.name}"] = value if style == "pulse" else par.value
        return True

    def taken(self) -> dict[str, float]:
        """`written`, emptied."""
        written, self.written = self.written, {}
        return written
