"""Helpers of the web link tests: stand-ins for a Web Server DAT, a Web Render TOP and a Panel COMP, and a world of
them with a link (`weblink/link.py`)."""
from __future__ import annotations

import json
import re
from types import SimpleNamespace
from typing import Any, cast

from littlelib.midi.mapper.weblink.link import WebLink

HELLO = json.dumps({"type": "link.hello", "version": 1})
ACCEPTED = "/?key=right"


class Server:
    def __init__(self) -> None:
        self.texts: list[tuple[str, Any]] = []
        self.closed: list[str] = []

    def webSocketSendText(self, client: str, text: str) -> None:
        self.texts.append((client, json.loads(text)))

    def webSocketClose(self, client: str) -> None:
        self.closed.append(client)


class Render:
    def __init__(self) -> None:
        self.scripts: list[str] = []

    def executeJavaScript(self, script: str) -> None:
        self.scripts.append(script)

    def code(self) -> str:
        """The code of the last claim call."""
        found = re.fullmatch(r"globalThis\.weblink\?\.claim\('([\w-]+)'\)", self.scripts[-1])
        assert found
        return found[1]


class World:
    def __init__(self) -> None:
        self.server, self.render, self.now = Server(), Render(), 0.0
        self.panel = SimpleNamespace(par=SimpleNamespace(cursor=SimpleNamespace(val="pointer")))
        self.received: list[tuple[str, Any]] = []
        self.joined: list[str] = []
        self.sizes: list[tuple[int, int]] = []
        self.link = self.make()

    def make(self) -> WebLink:
        """A link on the same operators, e.g. after the host's extension was made again."""
        return WebLink(lambda: cast("webserverDAT", self.server), lambda uri: uri == ACCEPTED,
                       lambda client, message: self.received.append((client, message)), self.joined.append,
                       lambda: cast("webrenderTOP", self.render), lambda: cast("COMP", self.panel), lambda: self.now,
                       self.sizes.append)

    def join(self, client: str) -> None:
        self.link.open(client, ACCEPTED)
        self.link.receive(client, HELLO)

    def claim(self, client: str, code: str) -> None:
        self.link.receive(client, json.dumps({"type": "link.claim", "code": code}))

    def point(self, client: str, name: str) -> None:
        self.link.receive(client, json.dumps({"type": "link.cursor", "name": name}))

    def size(self, client: str, width: float, height: float, ratio: float) -> None:
        self.link.receive(client, json.dumps({"type": "link.size", "width": width, "height": height, "ratio": ratio}))

    def cursor(self) -> str:
        return self.panel.par.cursor.val
