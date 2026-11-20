from __future__ import annotations

import json
import secrets
from typing import Any
from urllib.parse import parse_qs, urlsplit

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.surface_snapshot import snapshot
from littlelib.midi.surface.surface_targets import cells
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

FILES = {"/": ("text_page", "text/html"), "/view.js": ("text_script", "text/javascript")}
HELP = {
    "Selected": "Control selected on the map.",
    "Key": "Key of this session; a page needs it to open the socket (set on start).",
}


def droppedPars(item: Any) -> list[Par]:
    """The pars of a dropped item: a parameter arrives as a ParGroup. Anything else: none."""
    if isinstance(item, ParGroup):
        return list(item)
    return [item] if isinstance(item, Par) else []


class ViewExt(LittleExt):
    """Screen map of the surface: a page in `webrender`, served by `webserver` on 127.0.0.1. `Send` gives it the state
    snapshot (`in_state` and the surface pars); `Receive` applies its messages; `Drop` binds dropped pars to the
    control the page finds under the cursor."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._clients: set[str] = set()
        # Dropped pars that wait for the page's hit test, by request id.
        self._drops: dict[int, list[Par]] = {}
        self._drop = 0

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
        if parse_qs(urlsplit(uri).query).get("key") != [self.ownerComp.par.Key.eval()]:
            self._server().webSocketClose(client)
            return
        self._clients.add(client)
        self.Send()

    def Close(self, client: str) -> None:
        self._clients.discard(client)

    def Send(self) -> None:
        """Sends the state snapshot to the pages."""
        surface = parent.Surface.par
        info = {"page": int(surface.Page.eval()), "pages": int(surface.Pages.eval()),
                "status": surface.Status.eval(), "selected": self.ownerComp.par.Selected.eval()}
        self._send(snapshot(cells(self.ownerComp.opex("in_state").asType(DAT)), **info))

    def Receive(self, client: str, data: str) -> None:
        """One message of a page: `select`, `clear`, `page`, or `hit` (the answer to a drop)."""
        if client not in self._clients:
            return
        message = json.loads(data)
        kind, control = message.get("type"), str(message.get("control", ""))
        surface = requireExtension(parent.Surface, SurfaceExt)
        if kind == "select":
            setIfChanged(self.ownerComp.par.Selected, "val", control)
            self.Send()
        elif kind == "clear":
            surface.Clear(control)
        elif kind == "page":
            surface.Turn(1 if message.get("step", 1) > 0 else -1, extend=True)
        elif kind == "hit" and control:
            surface.Assign(control, self._drops.pop(message.get("id"), []))

    def Drop(self, items: list[Any], u: float, v: float) -> None:
        """Asks the page for the control at (u, v) of the panel; its `hit` answer binds the dropped pars."""
        pars = [par for item in items for par in droppedPars(item)]
        if not pars:
            return
        self._drop += 1
        self._drops = {self._drop: pars}
        self._send({"type": "hit", "id": self._drop, "u": u, "v": v})

    def Click(self, u: float, v: float) -> None:
        self.ownerComp.opex("webrender").asType(webrenderTOP).interactMouse(u, v, leftClick=1)

    def Show(self) -> None:
        self.ownerComp.openViewer()

    def _send(self, message: dict[str, Any]) -> None:
        text = json.dumps(message)
        for client in self._clients:
            self._server().webSocketSendText(client, text)

    def _server(self) -> webserverDAT:
        return self.ownerComp.opex("webserver").asType(webserverDAT)
