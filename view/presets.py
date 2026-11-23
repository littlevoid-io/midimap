"""What the screen map asks of the presets (`docs/presets.md`): recall and reset as plans (also as hover previews), the
file actions, and the preset fields of the `state` and `bindings` messages."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.surface.core.pages import layered

if TYPE_CHECKING:
    from littlelib.midi.surface.comp.plans import Plan
    from littlelib.midi.surface.core.protocol import Act, Bindings, Snapshot, ToHost
    from littlelib.midi.surface.surface import SurfaceExt


def recalled(surface: SurfaceExt, edit: Act, selected: list[str]) -> Plan | None:
    """The plan of `recall` or `reset` of a preset, or of `reset` of a control, the selection, a group or the auto
    group (the values of their targets); None for another action."""
    kind, name, action = edit["target"]["kind"], edit["target"]["name"], edit["action"]
    presets = surface.Presets
    if kind == "preset":
        return presets.recall(name) if action == "recall" else presets.reset() if action == "reset" else None
    return presets.revert(targeted(surface, kind, name, selected)) if action == "reset" else None


def targeted(surface: SurfaceExt, kind: str, name: str, selected: list[str]) -> list[str]:
    """The targets of a group of the map, of the auto group, or of the live rows of a control or the selected controls
    on the page shown."""
    mapping = surface.Map
    if kind == "group":
        return [row.target for row in mapping.rows if row.group == name]
    if kind == "auto":
        return [row.target for row in mapping.auto.group.rows] if mapping.auto.group else []
    controls = set(selected if kind == "selection" else [name])
    live = layered(mapping.rows, mapping.auto.groups(), mapping.page())
    return [row.target for row, _ in live if row.control in controls]


def performed(surface: SurfaceExt, message: ToHost, publish: Callable[[], None]) -> bool:
    """Runs a file action of the preset, `add`, `save`, `remove` (`act`) or a rename (`update` with `name`), then
    `publish`. True when `message` was one; a recall and a reset are plans (`recalled`)."""
    presets = surface.Presets
    if message["type"] == "update" and message["target"]["kind"] == "preset":
        name = message["properties"].get("name")
        if name is not None:
            presets.rename(name)
            publish()
        return True
    if message["type"] != "act" or message["target"]["kind"] != "preset":
        return False
    action = {"add": presets.create, "save": presets.save, "remove": presets.delete}.get(message["action"])
    if action is None:
        return False
    action()
    publish()
    return True


def stated(surface: SurfaceExt, message: Snapshot) -> Snapshot:
    """`message` with the current preset, whether the surface differs from it, and the preset note."""
    presets = surface.Presets
    return {**message, "preset": presets.current, "differs": presets.marks.differs, "note": presets.note}


def listed(surface: SurfaceExt, message: Bindings) -> Bindings:
    """`message` with the names of the presets and whether presets are on (a preset folder is set)."""
    presets = surface.Presets
    return {**message, "presets": presets.names, "folder": presets.path() is not None}
