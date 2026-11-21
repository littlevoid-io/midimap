from __future__ import annotations

import json
import secrets
from typing import Any

from littlelib.midi.surface.comp.plans import changed
from littlelib.midi.surface.comp.targets import cells
from littlelib.midi.surface.core.protocol import Drop, ToHost
from littlelib.midi.surface.core.snapshot import bound, snapshot
from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.clients import Clients
from littlelib.midi.surface.view.drops import Dropped, dropped, planned
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

FILES = {"/": ("text_page", "text/html"), "/view.js": ("text_script", "text/javascript"),
         "/drag.js": ("text_drag", "text/javascript"), "/render.js": ("text_render", "text/javascript")}
HELP = {
    "Selected": "Control selected on the map.",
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
        # What was dropped last, by the id of its hit test.
        self._drops: dict[int, Dropped] = {}
        self._drop = 0
        # What is dragged over the panel.
        self._hover: Dropped | None = None

    def onInitTD(self) -> None:
        self.Build()

    def Build(self) -> None:
        page = self._params.ensurePage("View", setToCurrent=False)
        self._params.ensureParameter(page, "Selected", "String", "", help=HELP["Selected"])
        key = self._params.ensureParameter(page, "Key", "String", "", readOnly=True, help=HELP["Key"])
        key.val = secrets.token_urlsafe(12)

    def Serve(self, uri: str, response: dict[str, Any]) -> dict[str, Any]:
        """The HTTP response for one of `FILES`; 404 for anything else."""
        if uri not in FILES:
            return response
        name, kind = FILES[uri]
        response.update({"statusCode": 200, "statusReason": "OK", "content-type": kind})
        response["data"] = self.ownerComp.opex(name).asType(textDAT).text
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
        self._clients.send(snapshot(state, int(surface.Page.eval()), int(surface.Pages.eval()),
                                    self.ownerComp.par.Selected.eval(), surface.Status.eval()))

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
            setIfChanged(self.ownerComp.par.Selected, "val", message["control"])
            self.Send()
        elif message["type"] == "page":
            surface.Turn(1 if message["step"] > 0 else -1, extend=True)
        elif message["type"] == "preview":
            found = changed(planned(surface.Edits, message["edit"], self._hover), surface.Map.page())
            self._clients.send({"type": "changes", "id": message["id"], "changes": found})
        elif message["type"] == "hit":
            drop: Drop = {"type": "drop", "control": message["control"], "insert": message["insert"]}
            surface.Edits.commit(planned(surface.Edits, drop, self._drops.pop(message["id"], None)))
        else:
            surface.Edits.commit(planned(surface.Edits, message, None))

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

    def Mouse(self, u: float, v: float, held: bool) -> None:
        """The left button over the panel, for the page: its press, the moves while it is held, its release."""
        self.ownerComp.opex("webrender").asType(webrenderTOP).interactMouse(u, v, left=held)

    def Show(self) -> None:
        self.ownerComp.openViewer()

    def ShowQr(self) -> None:
        """Opens the window of the QR code (`window_qr`: at the cursor, moved onto its display). Nothing while `Mapurl`
        is empty (`Map` or `Mapremote` off)."""
        if parent.Surface.par.Mapurl.eval():
            self.ownerComp.opex("window_qr").asType(windowCOMP).par.winopen.pulse()
