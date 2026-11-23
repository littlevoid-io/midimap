"""What the panel asks of the presets (`docs/presets.md`): recall, reset and delete as plans (also as hover
previews), the file actions, and the preset fields of the `state` message."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.pages import layered

if TYPE_CHECKING:
    from littlelib.midi.mapper.comp.plans import Plan
    from littlelib.midi.mapper.core.protocol import Act, Snapshot, ToHost
    from littlelib.midi.mapper.mapper import MapperExt


def recalled(mapper: MapperExt, edit: Act, selected: list[str]) -> Plan | None:
    """The plan of `recall`, `reset` or `remove` of a preset (`name` empty: the live state), or of `reset` of a
    control, the selection, a group or the auto group (the values of their targets); None for another action."""
    kind, name, action = edit["target"]["kind"], edit["target"]["name"], edit["action"]
    presets = mapper.Presets
    if kind == "preset" and action in ("recall", "remove"):
        return presets.recall(name) if action == "recall" else presets.remove(name)
    if kind == "preset":
        return presets.reset() if action == "reset" else None
    return presets.revert(targeted(mapper, kind, name, selected)) if action == "reset" else None


def targeted(mapper: MapperExt, kind: str, name: str, selected: list[str]) -> list[str]:
    """The targets of a group of the map, of the auto group, or of the live rows of a control or the selected controls
    on the page shown."""
    mapping = mapper.Map
    if kind == "group":
        return [row.target for row in mapping.rows if row.group == name]
    if kind == "auto":
        return [row.target for row in mapping.auto.group.rows] if mapping.auto.group else []
    controls = set(selected if kind == "selection" else [name])
    live = layered(mapping.rows, mapping.auto.groups(), mapping.page())
    return [row.target for row, _ in live if row.control in controls]


def performed(mapper: MapperExt, message: ToHost, send: Callable[[], None]) -> bool:
    """Runs a file action of a preset, `add` (a copy of the preset `name`; of the live state: a new preset from the
    mapper) or `save` (`act`), or a rename (`update` with `name`), then `send`. True when `message` was one; recall,
    reset and remove are plans (`recalled`)."""
    presets = mapper.Presets
    if message["type"] == "update" and message["target"]["kind"] == "preset":
        name = message["properties"].get("name")
        if name is not None:
            presets.rename(name)
            send()
        return True
    if message["type"] != "act" or message["target"]["kind"] != "preset" or message["action"] not in ("add", "save"):
        return False
    if message["action"] == "add":
        presets.duplicate(message["target"]["name"])
    else:
        presets.save()
    send()
    return True


def stated(mapper: MapperExt, message: Snapshot) -> Snapshot:
    """`message` with the named presets (the folder listed again), the current one (empty: the live state), whether
    the mapper differs from it, and the preset note. The fields are kept as sent (`Library.unsent`)."""
    presets = mapper.Presets
    presets.scan()
    shown = presets.shown()
    presets.sent = shown
    names, current, differs, note = shown
    return {**message, "presets": list(names), "preset": current, "differs": differs, "note": note}
