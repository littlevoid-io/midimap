from __future__ import annotations

import json
import secrets
from typing import Any
from urllib.parse import parse_qs, urlsplit

from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.surface_snapshot import snapshot
from littlelib.midi.surface.surface_targets import cells
from littlelib.midi.surface.view.view_edits import Dropped, dropped, land, regroup
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

FILES = {"/": ("text_page", "text/html"), "/view.js": ("text_script", "text/javascript"),
         "/drag.js": ("text_drag", "text/javascript")}
HELP = {
    "Selected": "Control selected on the map.",
    "Key": "Key of this session; a page needs it to open the socket (set on start).",
}


class ViewExt(LittleExt):
    """Screen map of the surface: a page in `webrender`, served by `webserver` on 127.0.0.1. `Send` gives it the state
    snapshot (`in_state`, the surface pars and its auto groups); `Receive` applies its messages; `Drop` binds dropped
    pars and maps dropped operators at the control the page finds under the cursor, and `Hover` / `Point` let it mark
    that control before the drop; `Mouse` hands it the held mouse."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._clients: set[str] = set()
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
        groups = requireExtension(parent.Surface, SurfaceExt).Map.auto.labels()
        info = {"page": int(surface.Page.eval()), "pages": int(surface.Pages.eval()), "groups": groups,
                "status": surface.Status.eval(), "selected": self.ownerComp.par.Selected.eval()}
        self._send(snapshot(cells(self.ownerComp.opex("in_state").asType(DAT)), **info))

    def Receive(self, client: str, data: str) -> None:
        """One message of a page: `select`, `clear`, `page`, `move`, `group`, or `hit` (the answer to a drop)."""
        if client not in self._clients:
            return
        message = json.loads(data)
        kind, control, insert = message.get("type"), str(message.get("control", "")), bool(message.get("insert"))
        surface = requireExtension(parent.Surface, SurfaceExt)
        if kind == "select":
            setIfChanged(self.ownerComp.par.Selected, "val", control)
            self.Send()
        elif kind == "clear":
            surface.Edits.clear(control)
        elif kind == "page":
            surface.Turn(1 if message.get("step", 1) > 0 else -1, extend=True)
        elif kind == "move":
            surface.Edits.move(str(message.get("source", "")), control, insert)
        elif kind == "group":
            regroup(surface.Edits, str(message.get("key", "")), str(message.get("action", "")), control)
        elif kind == "hit" and message.get("id") in self._drops:
            land(surface.Edits, self._drops.pop(message["id"]), control, insert)

    def Drop(self, items: list[Any], u: float, v: float) -> None:
        """Asks the page for the control at (u, v) of the panel; its `hit` answer binds the dropped pars and maps the
        dropped operators there."""
        found = dropped(items, self._shift())
        if found is None:
            return
        self._drop += 1
        self._drops = {self._drop: found}
        self._send({"type": "hit", "id": self._drop, "u": u, "v": v})

    def Hover(self, items: list[Any] | None) -> bool:
        """Items are dragged over the panel (None: no longer). True when a drop of them does something."""
        self._hover = None if items is None else dropped(items)
        if self._hover is None:
            self._send({"type": "hover"})
        return self._hover is not None

    def Point(self, u: float, v: float) -> None:
        """The cursor of a drag over the panel: the page marks what a drop there does."""
        if self._hover is not None:
            self._send({"type": "hover", "u": u, "v": v, "insert": not self._hover.sources})

    def Mouse(self, u: float, v: float, held: bool) -> None:
        """The left button over the panel, for the page: its press, the moves while it is held, its release."""
        self.ownerComp.opex("webrender").asType(webrenderTOP).interactMouse(u, v, left=held)

    def Show(self) -> None:
        self.ownerComp.openViewer()

    def _shift(self) -> bool:
        """Shift at the last key event (`keyboardin`): TouchDesigner tells a drop no modifier keys."""
        keys = self.ownerComp.opex("keyboardin").asType(keyboardinDAT)
        last = keys[keys.numRows - 1, "shift"]
        return keys.numRows > 1 and last is not None and last.val == "1"

    def _send(self, message: dict[str, Any]) -> None:
        text = json.dumps(message)
        for client in self._clients:
            self._server().webSocketSendText(client, text)

    def _server(self) -> webserverDAT:
        return self.ownerComp.opex("webserver").asType(webserverDAT)
