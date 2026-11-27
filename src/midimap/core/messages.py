"""The messages of a page (`ToHost`) applied to the host: drives and the mode, the selection, page turns, parameter
dialogs, previews, drops and edits; and the messages that tell the pages the state (`state`, `bindings`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from midimap.core.actions import available
from midimap.core.drops import answered, planned
from midimap.core.hints import restorable, unpinnable, unsorted
from midimap.core.menu import shifts
from midimap.core.owners import driven
from midimap.core.presetrequests import performed, stated
from midimap.core.snapshot import bound, snapshot

if TYPE_CHECKING:
    from midimap.core.host import Host
    from midimap.core.live import Live
    from midimap.core.protocol import (
        Act,
        Bindings,
        Drive,
        Snapshot,
        Switch,
        Target,
        ToHost,
        Update,
    )
    from midimap.core.storage import Store


def receive(host: Host, message: ToHost) -> None:
    """One message of a page. A `preview` is answered with `changes`; an edit is applied."""
    if message["type"] == "drive" or message["type"] == "switch":
        perform(host, message)
    elif message["type"] == "select":
        host.map.store.selected = message["controls"]
        host.sendState()
    elif message["type"] == "page":
        host.undo.commit(host.pages.turn(message["step"], extend=True))
    elif message["type"] == "layer":
        host.map.pick(message["layer"])
        host.flush()
    elif message["type"] == "open":
        opened(host, message["target"])
    elif message["type"] == "preview":
        host.ports.surface.send(answered(host, message, host.drags.hovered, host.map.store.selected))
    elif message["type"] == "hit":
        host.undo.commit(planned(host, *host.drags.landed(message), []))
    elif not performed(host.presets, message, host.sendState):
        edit(host, message)


def perform(host: Host, message: Drive | Switch) -> None:
    """`switch` sets the mode (`Panelmode`) and sends the state; `drive` drives a control in `perform`, and in `edit`
    while `Paneldriveinedit` is on (the hit areas of the page drive in `edit`)."""
    store = host.map.store
    if message["type"] == "switch":
        store.mode = message["mode"]
        host.sendState()
    elif store.mode == "perform" or store.flag("Paneldriveinedit"):
        host.drive(message["control"], message["value"])


def edit(host: Host, message: Act | Update) -> None:
    """Applies an edit of the map or of a preset; a copy is none. A preset edit also sends the state: the delete
    of a preset that is not current changes nothing else the panel is told of."""
    selected = host.map.store.selected
    if host.clipboard.copied(message, selected):
        return
    host.undo.commit(planned(host, message, None, selected))
    if message["target"]["kind"] == "preset":
        host.sendState()


def opened(host: Host, target: Target) -> None:
    """Opens the parameter dialog of each operator the rows of `target` drive, once per operator (`open`); the target
    `selection` is the selected controls. Targets whose par is not found open nothing."""
    mapping, targets = host.map, host.map.targets
    names = driven(mapping.rows, mapping.auto.groups(), mapping.page(), target, mapping.store.selected)
    found = [handle for name in names if (handle := mapping.found.get(name)) is not None]
    mapping.owners.open([handle for handle in found if targets.valid(handle)])


def stateOf(host: Live) -> Snapshot:
    """The `state` message: the state table of the last flush, the page shown, the selection, the device, the mode
    and its toggles, the layers, whether other machines reach the page without a key (`exposed`), the preset fields (`stated`), the actions a button can take (`available`) and the
    Shift action of each control (`shifts`)."""
    mapping, store, name = host.map, host.map.store, host.ports.device.current().NAME
    draft = mapping.page() > mapping.pages()
    found = snapshot(host.cells, store.page, store.pages, store.selected, host.connection.status, name,
                     store.mode, store.flag("Panelhardwarepositions"), store.flag("Paneldriveinedit"), draft,
                     layer=mapping.layer(), layers=mapping.layers(), exposed=exposed(store))
    found = stated(host.presets, found)
    listed = available(found["presets"], mapping.layers(), mapping.owners.actions())
    found["actions"] = [{"target": item.target, "label": item.label, "source": item.source} for item in listed]
    found["shifts"] = shifts(mapping.all)
    return found


def exposed(store: Store) -> bool:
    """True while other machines reach the page without a key: `Panelnetworkaccess` on, `Panelkeyrequired` off."""
    return store.flag("Panelnetworkaccess") and not store.flag("Panelkeyrequired")


def bindingsOf(host: Host) -> Bindings:
    """The `bindings` message: the bindings table of the last bind, the groups a sort would change, the controls a
    restore would change and the groups a pin would refuse."""
    return bound(host.table, unsorted(host), restorable(host), unpinnable(host))
