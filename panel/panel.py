from __future__ import annotations

from typing import TYPE_CHECKING, Any

import littlelib.td as td
import TDFunctions as tdf
from littlelib.midi.mapper.core.messages import receive
from littlelib.midi.mapper.mapper import MapperExt
from littlelib.midi.mapper.panel.access import answer, keyed, respond, socketKey
from littlelib.midi.mapper.panel.keys import chord
from littlelib.midi.mapper.panel.mouse import Mouse
from littlelib.midi.mapper.panel.port import free
from littlelib.midi.mapper.panel.rebuild import Rebuild
from littlelib.midi.mapper.panel.share import Share
from littlelib.midi.mapper.panel.view import View
from littlelib.utils.extensions.extensions import requireExtension
from littlelib.utils.extensions.little_ext import LittleExt
from littlelib.utils.weblink.link import WebLink

if TYPE_CHECKING:
    from littlelib.midi.mapper.core import drags
    from littlelib.midi.mapper.core.host import Host
    from littlelib.midi.mapper.core.protocol import ToHost

HELP = {
    "Selected": "Controls selected on the panel, separated by spaces.",
}


class PanelExt(LittleExt):
    """The panel of the mapper: a page in `webrender`, served by `webserver`. The messages are those of
    `core/protocol.py`, over the web link (`Link`, `utils/weblink`): the page of `webrender` claims the role `panel`,
    sets the cursor of this COMP and alone gets `pointer` and `keys`. A page the link welcomes makes the host tell
    every page the bindings and the state (`Tells.publish`); `_receive` applies their messages. `Drags`: the items
    dragged over the panel and dropped on it, held by the host. `Mouse` hands the page of `webrender` the mouse and
    the wheel of the panel. `Share` shows, opens and copies the address for another machine (`share.py`). `View` keeps
    the page at the size of this COMP, holds the last frame while it changes and opens and stores the window
    (`view.py`)."""

    def __init__(self, ownerComp: COMP):
        super().__init__(ownerComp)
        self.Link = WebLink(lambda: ownerComp.opex("webserver").asType(td.webserverDAT),
                            lambda uri: keyed(socketKey(uri), self._key()), self._receive,
                            lambda client: self._host().tells.publish(),
                            lambda: ownerComp.opex("webrender").asType(td.webrenderTOP), lambda: ownerComp,
                            sized=lambda size: self.View.painted(size))
        self._rebuild = Rebuild(ownerComp, self._logger, self.Link.send)
        self.Mouse = Mouse(ownerComp, self.Link.sendPanel, lambda: parent.Mapper.par.Panelmode.eval() == "perform")
        self.Share = Share(ownerComp, lambda: parent.Mapper.par.Panelurl.eval())
        self.View = View(ownerComp.asType(td.containerCOMP), lambda name, value: setattr(self, name, value),
                         self.Link.repaint, lambda: parent.Mapper, self._logger)
        # Read by expressions: the size of `webrender`; the held frame shown (`switch_view`).
        tdf.createProperty(self, "Resolution", self.View.size, dependable=True)
        tdf.createProperty(self, "Held", False, dependable=True)
        # Read by `webserver` (`active`): the server starts once its port is known to be free (`Claim`).
        tdf.createProperty(self, "Serving", False, dependable=True)

    def onInitTD(self) -> None:
        self.Build()
        self.Claim()
        self.View.changed()

    def Build(self) -> None:
        page = self._params.ensurePage("Panel", setToCurrent=False)
        self._params.ensureParameter(page, "Selected", "String", "", help=HELP["Selected"])

    def Serve(self, request: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
        """The HTTP response (`access.py`): the page (`text_page`, the file built from `web`; the loading page while it
        is built, `rebuild.py`) for a GET of `/` with the key of the mapper, an error page with its status otherwise."""
        page = self._rebuild.loading.page() or self._page()
        return respond(response, answer(request, self._key(), page))

    def _page(self) -> str:
        return self.ownerComp.opex("text_page").asType(textDAT).text

    def _key(self) -> str | None:
        """The key a socket needs (`Panelkey` of the mapper); None while `Panelkeyrequired` is off."""
        pars = parent.Mapper.par
        return pars.Panelkey.eval() if pars.Panelkeyrequired.eval() else None

    @property
    def Drags(self) -> drags.Drags:
        """What is dragged over the panel (`core/drags.py`), held by the host of the mapper."""
        return self._host().drags

    def _receive(self, client: str, message: ToHost) -> None:
        """One message of a welcomed page (`core/messages.py`)."""
        receive(self._host(), message)

    def _host(self) -> Host:
        return requireExtension(parent.Mapper, MapperExt).Host

    def Key(self, key: str, character: str, ctrl: bool = False, shift: bool = False) -> None:
        """A key pressed while the panel has the focus, for the page: text typed into a field of it; with Ctrl, a
        `keydown` of its own (`keys.py`)."""
        render = self.ownerComp.opex("webrender").asType(webrenderTOP)
        if ctrl:
            render.executeJavaScript(chord(key, shift))
            return
        render.sendKey(key, char=character, shift=shift)

    def Show(self) -> None:
        """Opens the window of the panel where it was (`place.py`). Without a built page it shows the loading page
        while the page is built (`rebuild.py`)."""
        self.Claim()
        self.View.open()
        self._rebuild.opened(bool(self._page()))

    def Claim(self) -> None:
        """Starts the server on `Panelport`, moved up to the first port no program serves (`port.py`); `Panelactive`
        off: no server. Called at the start, when the panel opens and when `Panelactive` changes."""
        pars = parent.Mapper.par
        active = bool(pars.Panelactive.eval())
        if self.Serving and active:
            return
        self.Serving = False
        if not active:
            return
        self.ownerComp.opex("webserver").cook(force=True)
        port = free(int(pars.Panelport.eval()))
        if port != pars.Panelport.eval():
            self._logger.warning("Port %d of the panel is served by another program: now %d", pars.Panelport.eval(), port)
            pars.Panelport.val = port
        self.Serving = True

    def Rebuild(self) -> None:
        """Builds the page again and loads it into a new browser (`rebuild.py`)."""
        self._rebuild.requested()
