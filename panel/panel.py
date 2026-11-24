from __future__ import annotations

import json
from typing import Any

from littlelib.midi.mapper.comp.targets import cells
from littlelib.midi.mapper.core.snapshot import bound, snapshot
from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.access import answer, respond
from littlelib.midi.mapper.panel.clients import Clients
from littlelib.midi.mapper.panel.drags import Drags
from littlelib.midi.mapper.panel.messages import Messages, selected
from littlelib.midi.mapper.panel.mouse import Mouse
from littlelib.midi.mapper.panel.pins import unpinnable
from littlelib.midi.mapper.panel.presets import stated
from littlelib.midi.mapper.panel.rebuild import Rebuild
from littlelib.midi.mapper.panel.restores import restorable
from littlelib.midi.mapper.panel.share import Share
from littlelib.midi.mapper.panel.sorts import unsorted
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt

HELP = {
    "Selected": "Controls selected on the panel, separated by spaces.",
}


class PanelExt(LittleExt):
    """The panel of the mapper: a page in `webrender`, served by `webserver`. The messages are those of
    `core/protocol.py`. `Send` gives the page the state snapshot (`in_state`, the mapper pars), `Publish` the bindings
    of every page (`in_bindings`) and the groups a sort would change; `Receive` applies its messages, answers its
    previews and opens parameter dialogs (`messages.py`); `Drags` takes the items dragged over the panel and dropped
    on it; `Mouse` hands it the mouse and the wheel of the panel. `Share` shows, opens and copies the address for another machine
    (`share.py`)."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self._clients = Clients(ownerComp, self._key)
        self._rebuild = Rebuild(ownerComp, self._logger, self._clients.send)
        self.Drags = Drags(self._clients.send, lambda: requireExtension(parent.Mapper, MapperExt))
        self.Mouse = Mouse(ownerComp, self._clients.send, lambda: parent.Mapper.par.Panelmode.eval() == "perform")
        self.Share = Share(ownerComp, lambda: parent.Mapper.par.Panelurl.eval())
        self._messages = Messages(ownerComp, self._clients.send, self.Send, self.Drags)

    def onInitTD(self) -> None:
        self.Build()

    def Build(self) -> None:
        page = self._params.ensurePage("Panel", setToCurrent=False)
        self._params.ensureParameter(page, "Selected", "String", "", help=HELP["Selected"])

    def Serve(self, request: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
        """The HTTP response (`access.py`): the page (`text_page`, the file built from `web`) for a GET of `/` with the
        key of the mapper, an error page with its status otherwise."""
        page = self.ownerComp.opex("text_page").asType(textDAT).text
        return respond(response, answer(request, self._key(), page))

    def Open(self, client: str, uri: str) -> None:
        """A page opened the socket: accepted with the key of the mapper, closed without."""
        if self._clients.open(client, uri):
            self.Send()
            self.Publish()

    def Close(self, client: str) -> None:
        self._clients.close(client)

    def Rekey(self) -> None:
        """`Panelkey` or `Panelkeyrequired` of the mapper changed: every page connects again."""
        self._clients.reset()

    def _key(self) -> str | None:
        """The key a page needs (`Panelkey` of the mapper); None while `Panelkeyrequired` is off."""
        pars = parent.Mapper.par
        return pars.Panelkey.eval() if pars.Panelkeyrequired.eval() else None

    def Send(self) -> None:
        """Sends the state snapshot to the pages."""
        mapper = parent.Mapper.par
        state = cells(self.ownerComp.opex("in_state").asType(DAT))
        extension = requireExtension(parent.Mapper, MapperExt)
        device = extension.DeviceName()
        draft = extension.Map.page() > extension.Map.pages()
        found = snapshot(state, int(mapper.Page.eval()), int(mapper.Pages.eval()), selected(self.ownerComp),
                         mapper.Status.eval(), device, mapper.Panelmode.eval(), bool(mapper.Panelhardwarepositions.eval()),
                         bool(mapper.Paneldriveinedit.eval()), draft, layer=extension.Map.picked(),
                         held=extension.Map.held(), layers=extension.Map.layers())
        self._clients.send(stated(extension, found))

    def Publish(self) -> None:
        """Sends the bindings of every page, the groups a sort would change, the controls a restore would change and
        the groups a pin would refuse to the pages, then the state."""
        mapper = requireExtension(parent.Mapper, MapperExt)
        table = cells(self.ownerComp.opex("in_bindings").asType(DAT))
        self._clients.send(bound(table, unsorted(mapper), restorable(mapper), unpinnable(mapper)))
        self.Send()

    def Receive(self, client: str, data: str) -> None:
        """One message of a page (`ToHost`, `messages.py`) from a client that was accepted."""
        if client in self._clients:
            self._messages.receive(requireExtension(parent.Mapper, MapperExt), json.loads(data))

    def Key(self, key: str, character: str, ctrl: bool = False, shift: bool = False) -> None:
        """A key pressed while the panel has the focus, for the page: text typed into a field of it."""
        self.ownerComp.opex("webrender").asType(webrenderTOP).sendKey(key, char=character, ctrl=ctrl, shift=shift)

    def Show(self) -> None:
        self.ownerComp.openViewer()

    def Rebuild(self) -> None:
        """Builds the page again and loads it into a new browser (`rebuild.py`)."""
        self._rebuild.start()
