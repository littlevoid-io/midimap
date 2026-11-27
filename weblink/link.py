"""The host side of the web link (`README.md`): called from the callbacks of a Web Server DAT. A page says hello, is
welcomed and joins the host; the page of the host's Web Render TOP claims the role `panel` with a one-time code, sets
the cursor of the host's Panel COMP, reports its size and repaints on request. Messages of type `link.*` belong to the link; every other
message of a welcomed page goes to the host. `accept` is the host's check of a socket. It logs nothing."""
from __future__ import annotations

import json
import time
from collections.abc import Callable
from typing import Any, Literal, TypedDict

from littlelib.midi.mapper.weblink.codes import Codes
from littlelib.midi.mapper.weblink.cursor import PanelCursor
from littlelib.midi.mapper.weblink.paint import REPAINT, painted

VERSION = 1
PREFIX = "link."
# Run on the Web Render TOP for each hello: a page without the link ignores it.
CLAIM = "globalThis.weblink?.claim('{code}')"


class Welcome(TypedDict):
    type: Literal["link.welcome"]
    version: int


class WebLink:
    """`server`, `render`, `panel`: the host's Web Server DAT, Web Render TOP and the Panel COMP that shows it (no
    `render`: no claims; no `panel`: no cursor). `accept(uri)`: the host's check of a new socket. `receive(client,
    message)`: a host message of a welcomed page. `joined(client)`: a page was welcomed; the host sends it its state.
    `sized(size)`: the page holding the role painted at `size` (`painted`), after each resize and each claim."""

    def __init__(self, server: Callable[[], webserverDAT], accept: Callable[[str], bool],
                 receive: Callable[[str, Any], None], joined: Callable[[str], None],
                 render: Callable[[], webrenderTOP] | None = None, panel: Callable[[], COMP] | None = None,
                 clock: Callable[[], float] = time.monotonic, sized: Callable[[tuple[int, int]], None] | None = None):
        self._server, self._accept, self._receive, self._joined = server, accept, receive, joined
        self._render, self._sized = render, sized
        self._cursor = PanelCursor(panel) if panel else None
        self._codes = Codes(clock)
        # The accepted sockets: True once welcomed.
        self._clients: dict[str, bool] = {}
        # The socket of the Web Render TOP's page; None until it claims.
        self.panel: str | None = None

    def open(self, client: str, uri: str) -> None:
        """`onWebSocketOpen`: a socket the host does not accept is closed."""
        if self._accept(uri):
            self._clients[client] = False
        else:
            self._server().webSocketClose(client)

    def close(self, client: str) -> None:
        """`onWebSocketClose`."""
        self._clients.pop(client, None)
        if client == self.panel:
            self._release()

    def stopped(self) -> None:
        """`onServerStop`: every socket is gone."""
        self._clients.clear()
        self._release()

    def closeAll(self) -> None:
        """Closes every socket, e.g. after the host's key changed; the pages connect again."""
        clients = list(self._clients)
        self.stopped()
        for client in clients:
            self._server().webSocketClose(client)

    def receive(self, client: str, data: str) -> None:
        """`onWebSocketReceiveText`. A socket this link did not accept (a link made again while pages stay connected)
        or one that sends before its hello is closed: the page connects again and says hello."""
        message: dict[str, Any] = json.loads(data)
        kind = str(message.get("type", ""))
        welcomed = self._clients.get(client)
        if welcomed is None or (not welcomed and kind != "link.hello"):
            self._refuse(client)
        elif kind.startswith(PREFIX):
            self._linked(client, kind, message)
        else:
            self._receive(client, message)

    def send(self, message: Any) -> None:
        """A host message to every welcomed page."""
        text = json.dumps(message)
        for client, welcomed in self._clients.items():
            if welcomed:
                self._server().webSocketSendText(client, text)

    def sendPanel(self, message: Any) -> None:
        """A host message to the page of the Web Render TOP only."""
        if self.panel is not None:
            self._server().webSocketSendText(self.panel, json.dumps(message))

    def repaint(self) -> None:
        """Asks the page of the Web Render TOP for one full repaint without a visible change (`link.repaint`)."""
        self.sendPanel(REPAINT)

    def inside(self, over: bool) -> None:
        """The pointer is over the Panel COMP, or left it. On entering without a claimed page a new claim is asked:
        a claim call the Web Render TOP dropped is made good."""
        if self._cursor is None:
            return
        entered = over and not self._cursor.over
        self._cursor.inside(over)
        if entered and self.panel is None and any(self._clients.values()):
            self._ask()

    def _linked(self, client: str, kind: str, message: dict[str, Any]) -> None:
        if kind == "link.hello":
            self._hello(client, message)
        elif kind == "link.claim" and self._codes.redeem(str(message.get("code", ""))):
            self._claim(client)
        elif kind == "link.cursor" and client == self.panel and self._cursor is not None:
            self._cursor.want(str(message.get("name", "")))
        elif kind == "link.size" and client == self.panel and self._sized is not None:
            self._sized(painted(message))

    def _hello(self, client: str, message: dict[str, Any]) -> None:
        """Welcomes a page of this version, lets the host send it its state, then asks for a claim."""
        if message.get("version") != VERSION:
            self._refuse(client)
            return
        self._clients[client] = True
        welcome: Welcome = {"type": "link.welcome", "version": VERSION}
        self._server().webSocketSendText(client, json.dumps(welcome))
        self._joined(client)
        self._ask()

    def _claim(self, client: str) -> None:
        if client != self.panel:
            self.panel = client
            if self._cursor is not None:
                self._cursor.reset()

    def _ask(self) -> None:
        """A new code to the page of the Web Render TOP; it claims with it over its own socket."""
        if self._render is not None:
            self._render().executeJavaScript(CLAIM.format(code=self._codes.issue()))

    def _release(self) -> None:
        self.panel = None
        if self._cursor is not None:
            self._cursor.reset()

    def _refuse(self, client: str) -> None:
        self.close(client)
        self._server().webSocketClose(client)
