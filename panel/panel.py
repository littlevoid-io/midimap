from __future__ import annotations

from typing import TYPE_CHECKING, Any

import littlelib.td as td
import TDFunctions as tdf
from littlelib.midi.mapper.comp.targets import cells
from littlelib.midi.mapper.core.snapshot import bound, snapshot
from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.access import answer, keyed, respond, socketKey
from littlelib.midi.mapper.panel.drags import Drags
from littlelib.midi.mapper.panel.keys import chord
from littlelib.midi.mapper.panel.messages import Messages, selected
from littlelib.midi.mapper.panel.mouse import Mouse
from littlelib.midi.mapper.panel.pins import unpinnable
from littlelib.midi.mapper.panel.presets import stated
from littlelib.midi.mapper.panel.rebuild import Rebuild
from littlelib.midi.mapper.panel.restores import restorable
from littlelib.midi.mapper.panel.share import Share
from littlelib.midi.mapper.panel.sorts import unsorted
from littlelib.midi.mapper.panel.view import View
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.weblink.link import WebLink

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import ToHost

HELP = {
    "Selected": "Controls selected on the panel, separated by spaces.",
}


class PanelExt(LittleExt):
    """The panel of the mapper: a page in `webrender`, served by `webserver`. The messages are those of
    `core/protocol.py`, over the web link (`Link`, `utils/weblink`): the page of `webrender` claims the role `panel`,
    sets the cursor of this COMP and alone gets `pointer` and `keys`. `Send` gives the pages the state snapshot
    (`in_state`, the mapper pars), `Publish` the bindings of every page (`in_bindings`) and the groups a sort would
    change, also to each page the link welcomes; `_receive` applies their messages, answers their previews and opens
    parameter dialogs (`messages.py`); `Drags` takes the items dragged over the panel and dropped on it; `Mouse` hands
    the page of `webrender` the mouse and the wheel of the panel. `Share` shows, opens and copies the address for
    another machine (`share.py`). `View` keeps the page at the size of this COMP, holds the last frame while it
    changes and opens and stores the window (`view.py`)."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self.Link = WebLink(lambda: ownerComp.opex("webserver").asType(td.webserverDAT),
                            lambda uri: keyed(socketKey(uri), self._key()), self._receive, lambda client: self.Publish(),
                            lambda: ownerComp.opex("webrender").asType(td.webrenderTOP), lambda: ownerComp,
                            sized=lambda size: self.View.painted(size))
        self._rebuild = Rebuild(ownerComp, self._logger, self.Link.send)
        self.Drags = Drags(self.Link.sendPanel, lambda: requireExtension(parent.Mapper, MapperExt))
        self.Mouse = Mouse(ownerComp, self.Link.sendPanel, lambda: parent.Mapper.par.Panelmode.eval() == "perform")
        self.Share = Share(ownerComp, lambda: parent.Mapper.par.Panelurl.eval())
        self._messages = Messages(ownerComp, self.Link.send, self.Send, self.Drags)
        self.View = View(ownerComp.asType(td.containerCOMP), lambda name, value: setattr(self, name, value),
                         self.Link.repaint, lambda: parent.Mapper, self._logger)
        # Read by expressions: the size of `webrender`; the held frame shown (`switch_view`).
        tdf.createProperty(self, "Resolution", self.View.size, dependable=True)
        tdf.createProperty(self, "Held", False, dependable=True)

    def onInitTD(self) -> None:
        self.Build()
        self.View.changed()

    def Build(self) -> None:
        page = self._params.ensurePage("Panel", setToCurrent=False)
        self._params.ensureParameter(page, "Selected", "String", "", help=HELP["Selected"])

    def Serve(self, request: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
        """The HTTP response (`access.py`): the page (`text_page`, the file built from `web`) for a GET of `/` with the
        key of the mapper, an error page with its status otherwise."""
        page = self.ownerComp.opex("text_page").asType(textDAT).text
        return respond(response, answer(request, self._key(), page))

    def _key(self) -> str | None:
        """The key a socket needs (`Panelkey` of the mapper); None while `Panelkeyrequired` is off."""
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
                         bool(mapper.Paneldriveinedit.eval()), draft, layer=extension.Map.layer(),
                         layers=extension.Map.layers())
        self.Link.send(stated(extension, found))

    def Publish(self) -> None:
        """Sends the bindings of every page, the groups a sort would change, the controls a restore would change and
        the groups a pin would refuse to the pages, then the state."""
        mapper = requireExtension(parent.Mapper, MapperExt)
        table = cells(self.ownerComp.opex("in_bindings").asType(DAT))
        self.Link.send(bound(table, unsorted(mapper), restorable(mapper), unpinnable(mapper)))
        self.Send()

    def _receive(self, client: str, message: ToHost) -> None:
        """One message of a welcomed page (`messages.py`)."""
        self._messages.receive(requireExtension(parent.Mapper, MapperExt), message)

    def Key(self, key: str, character: str, ctrl: bool = False, shift: bool = False) -> None:
        """A key pressed while the panel has the focus, for the page: text typed into a field of it; with Ctrl, a
        `keydown` of its own (`keys.py`)."""
        render = self.ownerComp.opex("webrender").asType(webrenderTOP)
        if ctrl:
            render.executeJavaScript(chord(key, shift))
            return
        render.sendKey(key, char=character, shift=shift)

    def Show(self) -> None:
        """Opens the window of the panel where it was (`place.py`)."""
        self.View.open()

    def Rebuild(self) -> None:
        """Builds the page again and loads it into a new browser (`rebuild.py`)."""
        self._rebuild.start()
