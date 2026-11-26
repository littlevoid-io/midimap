"""The inputs of the browser host (`bridge.py`), by kind: what the page sends (`ToWorker` of
`web/src/host/messages.ts`) and what the worker runtime adds (`load`, `fire`, `frame`). Each wires an event to the core
host, as the callbacks of the `mapper` COMP do in TouchDesigner."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from littlelib.midi.mapper.core.drops import Dropped, planned
from littlelib.midi.mapper.core.fields import FIELDS, changed
from littlelib.midi.mapper.core.messages import receive
from littlelib.midi.mapper.core.profile import bindable

if TYPE_CHECKING:
    from littlelib.midi.mapper.browser.bridge import Bridge
    from littlelib.midi.mapper.core.protocol import Drop

Message = dict[str, Any]


def load(bridge: Bridge, message: Message) -> None:
    """The start (`MapperExt.Load`, `StartPresets`): an invalid map shows as the status and starts nothing."""
    host = bridge.host
    try:
        host.load(bridge.profile, bindable(bridge.profile))
    except ValueError as error:
        host.connection.note(str(error))
        return
    host.connect(True)
    host.presets.start()


def scanned(bridge: Bridge, message: Message) -> None:
    """The page answered a scan with the names of its MIDI ports; `note`: why Web MIDI is not available, shown as the
    status."""
    bridge.device.scanned(message["id"], message["inputs"], message["outputs"])
    noted(bridge, message["note"])


def opened(bridge: Bridge, message: Message) -> None:
    """The page answered an open request; `note` as for `scanned`."""
    bridge.device.opened(message["id"], message["connected"])
    noted(bridge, message["note"])


def noted(bridge: Bridge, note: str) -> None:
    if note:
        bridge.host.connection.note(note)


def params(bridge: Bridge, message: Message) -> None:
    """The adapters of the page changed their params: the map binds them again (`opexec_targets`), Follow too."""
    bridge.targets.update(message["params"])
    bridge.host.bind()
    bridge.host.poll()


def values(bridge: Bridge, message: Message) -> None:
    """Values changed on the page: feedback and marks (`Flush` on a control par, then a poll)."""
    bridge.targets.set(message["values"])
    bridge.host.flush()
    bridge.host.poll()


def active(bridge: Bridge, message: Message) -> None:
    """The active owner of the page changed: Follow follows it (`Poll`)."""
    bridge.targets.follow(message["owner"])
    bridge.host.poll()


def dropped(bridge: Bridge, targets: list[str], owners: list[str]) -> Dropped | None:
    """The params of `targets` and the owners of `owners` (folders, as operators in TouchDesigner) that exist, in
    their order, as dragged items; None without any."""
    found = bridge.targets.find(targets)
    pars = [found[target] for target in targets if target in found]
    sources = [source for key in owners if (source := bridge.targets.owner(key)) is not None]
    return Dropped(pars, sources) if pars or sources else None


def items(bridge: Bridge, dragged: Message | None) -> Dropped | None:
    """What the page drags (`Dragged` of `web/src/host/drags.ts`); None: nothing."""
    return None if dragged is None else dropped(bridge, dragged["targets"], dragged["owners"])


def drop(bridge: Bridge, message: Message) -> None:
    """Params and owners dropped on the panel at (`u`, `v`) from its bottom left; nothing is dragged over it
    anymore."""
    drags = bridge.host.drags
    drags.drop(items(bridge, message["items"]), message["u"], message["v"])
    drags.hovered = None


def bind(bridge: Bridge, message: Message) -> None:
    """Params bound to `control` by a call of the app: the edit of a drop there (the `hit` of `core/messages.py`)."""
    drop: Drop = {"type": "drop", "control": message["control"], "insert": False}
    bridge.host.undo.commit(planned(bridge.host, drop, dropped(bridge, message["targets"], []), []))


def history(bridge: Bridge, message: Message) -> None:
    """`undo` or `redo` of the undo stack, while it has a step."""
    stack = bridge.history
    if message["step"] == "undo" and stack.steps:
        stack.undo()
    elif message["step"] == "redo" and stack.undone:
        stack.redo()


def flag(bridge: Bridge, message: Message) -> None:
    """A toggle of the mapper set by the app: `Active` starts the device again (`RESTART` of `parexec_mapper`), a field
    goes to the host (`core/fields.py`)."""
    name, host = message["name"], bridge.host
    bridge.store.flags[name] = bool(message["value"])
    if name == "Active":
        host.start()
    elif name in FIELDS:
        changed(host, name)


# What a handler returns is not used.
HANDLERS: dict[str, Callable[[Bridge, Message], object]] = {
    "load": load,
    "connect": lambda bridge, message: bridge.host.tells.publish(),
    "panel": lambda bridge, message: receive(bridge.host, message["message"]),
    "midi": lambda bridge, message: bridge.host.receive(tuple(message["message"]), message["time"]),
    "scanned": scanned,
    "opened": opened,
    "fire": lambda bridge, message: bridge.device.fire(message["id"]),
    "reconnect": lambda bridge, message: bridge.host.reconnect(),
    "params": params,
    "values": values,
    "active": active,
    "drag": lambda bridge, message: bridge.host.drags.hover(items(bridge, message["items"])),
    "point": lambda bridge, message: bridge.host.drags.point(message["u"], message["v"]),
    "drop": drop,
    "bind": bind,
    "act": lambda bridge, message: bridge.host.act(message["action"]),
    "history": history,
    "flag": flag,
    "save": lambda bridge, message: bridge.host.save(),
    "frame": lambda bridge, message: bridge.surface.end(),
}
