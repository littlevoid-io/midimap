"""The pages connected to the socket of the screen map."""
from __future__ import annotations

import json
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

import littlelib.td as td

if TYPE_CHECKING:
    from littlelib.midi.surface.core.protocol import ToPage


class Clients:
    def __init__(self, ownerComp: COMP):
        self._comp = ownerComp
        self._names: set[str] = set()

    def __contains__(self, client: str) -> bool:
        return client in self._names

    def open(self, client: str, uri: str) -> bool:
        """Accepts a page that names the key of this session in `uri`; closes its socket otherwise."""
        accepted = parse_qs(urlsplit(uri).query).get("key") == [self._comp.par.Key.eval()]
        if accepted:
            self._names.add(client)
        else:
            self._server().webSocketClose(client)
        return accepted

    def close(self, client: str) -> None:
        self._names.discard(client)

    def send(self, message: ToPage) -> None:
        text = json.dumps(message)
        for client in self._names:
            self._server().webSocketSendText(client, text)

    def _server(self) -> webserverDAT:
        return self._comp.opex("webserver").asType(td.webserverDAT)
