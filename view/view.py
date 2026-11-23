from __future__ import annotations

import json
from typing import Any

from littlelib.midi.surface.comp.targets import cells
from littlelib.midi.surface.core.protocol import Act, Drive, Switch, ToHost, Update
from littlelib.midi.surface.core.snapshot import bound, snapshot
from littlelib.midi.surface.surface import SurfaceExt
from littlelib.midi.surface.view.access import answer, respond
from littlelib.midi.surface.view.clients import Clients
from littlelib.midi.surface.view.drags import Drags
from littlelib.midi.surface.view.drops import answered, planned
from littlelib.midi.surface.view.panel import Panel
from littlelib.midi.surface.view.panels import openParameters
from littlelib.midi.surface.view.pins import unpinnable
from littlelib.midi.surface.view.presets import performed, stated
from littlelib.midi.surface.view.rebuild import Rebuild
from littlelib.midi.surface.view.restores import restorable
from littlelib.midi.surface.view.share import Share
from littlelib.midi.surface.view.sorts import unsorted
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.params.params import setIfChanged

HELP = {
    "Selected": "Controls selected on the map, separated by spaces.",
}


class ViewExt(LittleExt):
    """Screen map of the surface: a page in `webrender`, served by `webserver`. The messages are those of
    `core/protocol.py`. `Send` gives the page the state snapshot (`in_state`, the surface pars), `Publish` the bindings
    of every page (`in_bindings`) and the groups a sort would change; `Receive` applies its messages, answers its
    previews and opens parameter dialogs; `Drags` takes the items dragged over the panel and dropped on it; `Panel`
    hands it the mouse and the wheel of the panel. `Share` shows, opens and copies the address for another machine
    (`share.py`)."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._clients = Clients(ownerComp, self._key)
        self._rebuild = Rebuild(ownerComp, self._logger, self._clients.send)
        self.Drags = Drags(self._clients.send, lambda: requireExtension(parent.Surface, SurfaceExt))
        self.Panel = Panel(ownerComp, self._clients.send, lambda: parent.Surface.par.Mode.eval() == "perform")
        self.Share = Share(ownerComp, lambda: parent.Surface.par.Mapurl.eval())

    def onInitTD(self) -> None:
        self.Build()

    def Build(self) -> None:
        page = self._params.ensurePage("View", setToCurrent=False)
        self._params.ensureParameter(page, "Selected", "String", "", help=HELP["Selected"])

    def Serve(self, request: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
        """The HTTP response (`access.py`): the page (`text_page`, the file built from `web`) for a GET of `/` with the
        key of the surface, an error page with its status otherwise."""
        page = self.ownerComp.opex("text_page").asType(textDAT).text
        return respond(response, answer(request, self._key(), page))

    def Open(self, client: str, uri: str) -> None:
        """A page opened the socket: accepted with the key of the surface, closed without."""
        if self._clients.open(client, uri):
            self.Send()
            self.Publish()

    def Close(self, client: str) -> None:
        self._clients.close(client)

    def Rekey(self) -> None:
        """`Mapkey` or `Mapkeyed` of the surface changed: every page connects again."""
        self._clients.reset()

    def _key(self) -> str | None:
        """The key a page needs (`Mapkey` of the surface); None while `Mapkeyed` is off."""
        pars = parent.Surface.par
        return pars.Mapkey.eval() if pars.Mapkeyed.eval() else None

    def Send(self) -> None:
        """Sends the state snapshot to the pages."""
        surface = parent.Surface.par
        state = cells(self.ownerComp.opex("in_state").asType(DAT))
        extension = requireExtension(parent.Surface, SurfaceExt)
        device = extension.DeviceName()
        draft = extension.Map.page() > extension.Map.pages()
        self._clients.send(stated(extension, snapshot(state, int(surface.Page.eval()), int(surface.Pages.eval()),
                                  self._selected(), surface.Status.eval(), device, surface.Mode.eval(),
                                  bool(surface.Showhardwarepositions.eval()), bool(surface.Editdrive.eval()), draft)))

    def Publish(self) -> None:
        """Sends the bindings of every page, the groups a sort would change, the controls a restore would change and
        the groups a pin would refuse to the pages, then the state."""
        surface = requireExtension(parent.Surface, SurfaceExt)
        table = cells(self.ownerComp.opex("in_bindings").asType(DAT))
        self._clients.send(bound(table, unsorted(surface), restorable(surface), unpinnable(surface)))
        self.Send()

    def Receive(self, client: str, data: str) -> None:
        """One message of a page (`ToHost`). A `preview` is answered with `changes`; an edit is applied."""
        if client not in self._clients:
            return
        message: ToHost = json.loads(data)
        surface = requireExtension(parent.Surface, SurfaceExt)
        if message["type"] == "drive" or message["type"] == "switch":
            self._perform(surface, message)
            return
        if message["type"] == "select":
            setIfChanged(self.ownerComp.par.Selected, "val", " ".join(message["controls"]))
            self.Send()
        elif message["type"] == "page":
            surface.Undo.commit(surface.Pages.turn(message["step"], extend=True))
        elif message["type"] == "open":
            openParameters(surface, message["target"], self._selected())
        elif message["type"] == "preview":
            self._clients.send(answered(surface, message, self.Drags.hovered, self._selected()))
        elif message["type"] == "hit":
            surface.Undo.commit(planned(surface, *self.Drags.landed(message), []))
        elif not performed(surface, message, self.Send):
            self._edit(surface, message)

    def _perform(self, surface: SurfaceExt, message: Drive | Switch) -> None:
        """`switch` sets `Mode` of the surface; `drive` drives a control in `perform`, and in `edit` while `Editdrive`
        is on (the hit areas of the page drive in `edit`). A preset action it ran sends the state."""
        pars = parent.Surface.par
        if message["type"] == "switch":
            setIfChanged(pars.Mode, "val", message["mode"])
        elif pars.Mode.eval() == "perform" or pars.Editdrive.eval():
            surface.Drive(message["control"], message["value"])
            if surface.Presets.unsent():
                self.Send()

    def _edit(self, surface: SurfaceExt, message: Act | Update) -> None:
        """Applies an edit of the map or of a preset. A preset edit also sends the state: the delete of a preset that
        is not current changes no table the view watches."""
        surface.Undo.commit(planned(surface, message, None, self._selected()))
        if message["target"]["kind"] == "preset":
            self.Send()

    def _selected(self) -> list[str]:
        return self.ownerComp.par.Selected.eval().split()

    def Key(self, key: str, character: str, ctrl: bool = False, shift: bool = False) -> None:
        """A key pressed while the panel has the focus, for the page: text typed into a field of it."""
        self.ownerComp.opex("webrender").asType(webrenderTOP).sendKey(key, char=character, ctrl=ctrl, shift=shift)

    def Show(self) -> None:
        self.ownerComp.openViewer()

    def Rebuild(self) -> None:
        """Builds the page again and loads it into a new browser (`rebuild.py`)."""
        self._rebuild.start()
