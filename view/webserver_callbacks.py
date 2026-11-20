from __future__ import annotations

from typing import Any

from littlelib.midi.surface.view.view import ViewExt
from littlelib.utils.extensions.extensions import requireExtension


def onHTTPRequest(dat: webserverDAT, request: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
    return requireExtension(parent.View, ViewExt).Serve(request["uri"], response)


def onWebSocketOpen(dat: webserverDAT, client: str, uri: str) -> None:
    requireExtension(parent.View, ViewExt).Open(client, uri)


def onWebSocketClose(dat: webserverDAT, client: str) -> None:
    requireExtension(parent.View, ViewExt).Close(client)


def onWebSocketReceiveText(dat: webserverDAT, client: str, data: str) -> None:
    requireExtension(parent.View, ViewExt).Receive(client, data)
