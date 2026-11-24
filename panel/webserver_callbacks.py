"""The Web Server DAT of the panel: the page over HTTP (`PanelExt.Serve`), its sockets through the web link."""
from __future__ import annotations

from typing import Any

from littlelib.midi.mapper.panel.panel import PanelExt
from littlelib.utils.extensions.extensions import requireExtension


def onHTTPRequest(dat: webserverDAT, request: dict[str, Any], response: dict[str, Any]) -> dict[str, Any]:
    return requireExtension(parent.Panel, PanelExt).Serve(request, response)


def onWebSocketOpen(dat: webserverDAT, client: str, uri: str) -> None:
    requireExtension(parent.Panel, PanelExt).Link.open(client, uri)


def onWebSocketClose(dat: webserverDAT, client: str) -> None:
    requireExtension(parent.Panel, PanelExt).Link.close(client)


def onWebSocketReceiveText(dat: webserverDAT, client: str, data: str) -> None:
    requireExtension(parent.Panel, PanelExt).Link.receive(client, data)


def onServerStop(dat: webserverDAT) -> None:
    requireExtension(parent.Panel, PanelExt).Link.stopped()
