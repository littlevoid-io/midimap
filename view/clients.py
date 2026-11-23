"""The pages connected to the socket of the screen map."""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.view.access import keyed, socketKey

if TYPE_CHECKING:
    from littlelib.midi.surface.core.protocol import ToPage


class Clients:
    def __init__(self, ownerComp: COMP, key: Callable[[], str | None]):
        """`key` gives the key of the surface; None while none is required."""
        self._comp = ownerComp
        self._key = key
        self._names: set[str] = set()

    def __contains__(self, client: str) -> bool:
        return client in self._names

    def open(self, client: str, uri: str) -> bool:
        """Accepts a page that names the key in `uri`; closes its socket otherwise."""
        accepted = keyed(socketKey(uri), self._key())
        if accepted:
            self._names.add(client)
        else:
            self._server().webSocketClose(client)
        return accepted

    def close(self, client: str) -> None:
        self._names.discard(client)

    def reset(self) -> None:
        """Closes every socket: the key changed. A page with the key connects again."""
        names, self._names = self._names, set()
        for client in names:
            self._server().webSocketClose(client)

    def send(self, message: ToPage) -> None:
        text = json.dumps(message)
        for client in self._names:
            self._server().webSocketSendText(client, text)

    def _server(self) -> webserverDAT:
        return self._comp.opex("webserver").asType(td.webserverDAT)
