"""Fields of the `Store` that the program of the host changed (TouchDesigner: a par set by hand or by an expression),
reported by their par name: what the host does then. A report of a change `core` made itself changes nothing more."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from midimap.core.host import Host

# Fields of the panel that only the `state` message shows.
PANEL = ("Panelmode", "Paneldriveinedit", "Panelhardwarepositions", "Panelnetworkaccess", "Panelkeyrequired")
# The pars of the encoder steps (`core/turns.py`).
TURNS = ("Encodersteps", "Encodertogglethreshold", "Encoderstepthreshold")
FIELDS = ("Page", "Layer", "Preset", "Changemarks", "Followselection", "Followclosegaps", "Encodersteps",
          "Encodertogglethreshold", "Encoderstepthreshold",
          "Autoreconnect",
          *PANEL)


def changed(host: Host, name: str) -> None:
    """`Page` and `Layer` bind the page shown (`Host.flush`); `Preset` recalls the preset (`Presets.pick`);
    `Changemarks` shows or hides the change marks; `Followselection` off ends Follow: what was not saved to the map is
    gone; `Followclosegaps` lays out the auto group again; `TURNS` bind again; `Autoreconnect`: `Connection.toggled`; `PANEL`: the state."""
    store = host.map.store
    if name in ("Page", "Layer"):
        host.flush()
    elif name == "Preset":
        host.undo.commit(host.presets.pick(store.preset))
    elif name == "Changemarks":
        host.flush()
        host.sendState()
    elif name == "Followselection" and not store.flag(name):
        host.undo.commit(host.groups.release())
    elif name == "Followclosegaps" or name in TURNS:
        host.bind()
    elif name == "Autoreconnect":
        host.connection.toggled()
    elif name in PANEL:
        host.sendState()
