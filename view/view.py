from __future__ import annotations

import json
import secrets
from typing import Any

from littlelib.midi.surface.comp.targets import cells
from littlelib.midi.surface.core.protocol import Drop, ToHost
from littlelib.midi.surface.core.snapshot import bound, snapshot
from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.clients import Clients
from littlelib.midi.surface.view.drops import Dropped, answered, dropped, planned
from littlelib.midi.surface.view.rebuild import Rebuild
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

HELP = {
    "Selected": "Controls selected on the map, separated by spaces.",
    "Key": "Key of this session; a page needs it to open the socket (set on start).",
}


class ViewExt(LittleExt):
    """Screen map of the surface: a page in `webrender`, served by `webserver`. The messages are those of
    `core/protocol.py`. `Send` gives the page the state snapshot (`in_state` and the surface pars), `Publish` the
    bindings of every page (`in_bindings`); `Receive` applies its messages and answers its previews; `Drop` binds
    dropped pars and writes dropped operators to the map at the control the page finds under the cursor, and `Hover`
    / `Point` let it mark that control before the drop; `Mouse` hands it the held mouse. `ShowQr` opens the QR code
    of the address for another machine (`script_qr`, `window_qr`)."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._clients = Clients(ownerComp)
        self._rebuild = Rebuild(ownerComp, self._logger, self._clients.send)
        # What was dropped last, by the id of its hit test.
        self._drops: dict[int, Dropped] = {}
        self._drop = 0
        # What is dragged over the panel.
        self._hover: Dropped | None = None
        # Ctrl and Shift as the pages know them.
        self._keys = (False, False)

    def onInitTD(self) -> None:
        self.Build()

    def Build(self) -> None:
        page = self._params.ensurePage("View", setToCurrent=False)
        self._params.ensureParameter(page, "Selected", "String", "", help=HELP["Selected"])
        key = self._params.ensureParameter(page, "Key", "String", "", readOnly=True, help=HELP["Key"])
        key.val = secrets.token_urlsafe(12)

    def Serve(self, uri: str, response: dict[str, Any]) -> dict[str, Any]:
        """The HTTP response for the page (`/`: `text_page`, the file built from `web`); 404 for anything else."""
        if uri != "/":
            return response
        response.update({"statusCode": 200, "statusReason": "OK", "content-type": "text/html"})
        response["data"] = self.ownerComp.opex("text_page").asType(textDAT).text
        return response

    def Open(self, client: str, uri: str) -> None:
        """A page opened the socket: accepted with the key of this session, closed without."""
        if self._clients.open(client, uri):
            self.Send()
            self.Publish()

    def Close(self, client: str) -> None:
        self._clients.close(client)

    def Send(self) -> None:
        """Sends the state snapshot to the pages."""
        surface = parent.Surface.par
        state = cells(self.ownerComp.opex("in_state").asType(DAT))
        device = requireExtension(parent.Surface, SurfaceExt).DeviceName()
        self._clients.send(snapshot(state, int(surface.Page.eval()), int(surface.Pages.eval()),
                                    self._selected(), surface.Status.eval(), device))

    def Publish(self) -> None:
        """Sends the bindings of every page to the pages."""
        self._clients.send(bound(cells(self.ownerComp.opex("in_bindings").asType(DAT))))

    def Receive(self, client: str, data: str) -> None:
        """One message of a page (`ToHost`). A `preview` is answered with `changes`; an edit is applied."""
        if client not in self._clients:
            return
        message: ToHost = json.loads(data)
        surface = requireExtension(parent.Surface, SurfaceExt)
        if message["type"] == "select":
            setIfChanged(self.ownerComp.par.Selected, "val", " ".join(message["controls"]))
            self.Send()
        elif message["type"] == "page":
            surface.Edits.commit(surface.Pages.turn(message["step"], extend=True))
        elif message["type"] == "preview":
            self._clients.send(answered(surface, message, self._hover, self._selected()))
        elif message["type"] == "hit":
            drop: Drop = {"type": "drop", "control": message["control"], "insert": message["insert"]}
            surface.Edits.commit(planned(surface, drop, self._drops.pop(message["id"], None), []))
        else:
            surface.Edits.commit(planned(surface, message, None, self._selected()))

    def _selected(self) -> list[str]:
        return self.ownerComp.par.Selected.eval().split()

    def Drop(self, items: list[Any], u: float, v: float) -> None:
        """Asks the page for the control at (u, v) of the panel; its `hit` answer binds the dropped pars and maps the
        dropped operators there."""
        found = dropped(items)
        if found is None:
            return
        self._drop += 1
        self._drops = {self._drop: found}
        self._clients.send({"type": "locate", "id": self._drop, "u": u, "v": v})

    def Hover(self, items: list[Any] | None) -> bool:
        """Items are dragged over the panel (None: no longer). True when a drop of them does something."""
        self._hover = None if items is None else dropped(items)
        if self._hover is None:
            self._clients.send({"type": "leave"})
        return self._hover is not None

    def Point(self, u: float, v: float) -> None:
        """The cursor of a drag over the panel: the page marks what a drop there does."""
        if self._hover is not None:
            self._clients.send({"type": "hover", "u": u, "v": v, "insert": not self._hover.sources})

    def Mouse(self, u: float, v: float, held: bool, ctrl: bool = False, shift: bool = False) -> None:
        """The left button over the panel, for the page: its press, the moves while it is held, its release. `ctrl`
        and `shift`: the keys held with it, sent to the page when they change (the panel passes it no keys)."""
        if (ctrl, shift) != self._keys:
            self._keys = (ctrl, shift)
            self._clients.send({"type": "keys", "ctrl": ctrl, "shift": shift})
        self.ownerComp.opex("webrender").asType(webrenderTOP).interactMouse(u, v, left=held)

    def Key(self, key: str, character: str, ctrl: bool = False, shift: bool = False) -> None:
        """A key pressed while the panel has the focus, for the page: text typed into a field of it."""
        self.ownerComp.opex("webrender").asType(webrenderTOP).sendKey(key, char=character, ctrl=ctrl, shift=shift)

    def Show(self) -> None:
        self.ownerComp.openViewer()

    def Rebuild(self) -> None:
        """Builds the page again and loads it into a new browser (`rebuild.py`)."""
        self._rebuild.start()

    def ShowQr(self) -> None:
        """Opens the window of the QR code (`window_qr`: at the cursor, moved onto its display). Nothing while `Mapurl`
        is empty (`Map` or `Mapremote` off)."""
        if parent.Surface.par.Mapurl.eval():
            self.ownerComp.opex("window_qr").asType(windowCOMP).par.winopen.pulse()
