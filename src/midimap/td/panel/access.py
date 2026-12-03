"""Access to the panel: what the Web Server DAT of `panel` answers, and whether a socket names the key of the
`midimap` COMP (`Panelkey`). The page is served for a GET of `/` with the key; every other request gets `error.html`
with its status. No page tells the key, and none echoes the request. A key of None: no key is required
(`Panelkeyrequired` off)."""
from __future__ import annotations

import hmac
from collections.abc import Mapping
from dataclasses import dataclass, field
from html import escape
from pathlib import Path
from string import Template
from typing import Any
from urllib.parse import parse_qs, urlsplit

PATH = "/"
METHOD = "GET"
TEMPLATE = Template((Path(__file__).parent / "error.html").read_text(encoding="utf-8"))
# The error page loads nothing and runs nothing; a browser keeps no copy of it.
ERROR_HEADERS = {
    "content-type": "text/html; charset=utf-8",
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'",
}
# No browser keeps a copy of the page: a kept one opens under an address the panel no longer serves (http after HTTPS
# went on, or the reverse), and its socket then fails without a reason shown.
PAGE_HEADERS = {"content-type": "text/html", "Cache-Control": "no-store"}
OPEN = ("Open the panel from its midimap COMP, page Panel: Open (Panelopen) on this machine; on another machine, "
        "with Network Access (Panelnetworkaccess) on, the address in URL (Panelurl) or its QR code (Show QR Code, "
        "Panelshowqrcode).")


@dataclass(frozen=True)
class Error:
    status: int
    reason: str
    title: str
    text: str
    hint: str = OPEN
    headers: Mapping[str, str] = field(default_factory=dict)


NOT_FOUND = Error(404, "Not Found", "Not found", "The panel has one page, at /.")
NOT_ALLOWED = Error(405, "Method Not Allowed", "Method not allowed", "The panel answers GET requests only.",
                    headers={"Allow": METHOD})
NO_KEY = Error(403, "Forbidden", "No key", "This address has no key. The panel opens only with the key of "
               "its midimap COMP (Key, Panelkey).")
WRONG_KEY = Error(403, "Forbidden", "Wrong key", "The key in this address is not the key of the midimap COMP "
                  "(Key, Panelkey).")
NOT_BUILT = Error(500, "Internal Server Error", "Page not built", "The page of the panel (panel/panel.html) is "
                  "missing or empty.", "Build it: pulse Rebuild Panel (Rebuildpanel) on the midimap COMP (needs Node), "
                  "or run npm run build in midimap/web.")


@dataclass(frozen=True)
class Answer:
    status: int
    reason: str
    data: str
    headers: Mapping[str, str]


def keyed(given: str | None, key: str | None) -> bool:
    """True when `given` is the key, or when none is required (`key` None). Constant-time; no key is ever right
    while the key is empty."""
    if key is None:
        return True
    if not given or not key:
        return False
    return hmac.compare_digest(given.encode(), key.encode())


def socketKey(uri: str) -> str | None:
    """The key a socket names in the query of `uri`; None without one, or with several."""
    values = parse_qs(urlsplit(uri).query).get("key", [])
    return values[0] if len(values) == 1 else None


def answer(request: Mapping[str, Any], key: str | None, page: str) -> Answer:
    """The answer to an HTTP request of the Web Server DAT (`method`, `uri`: the path, `pars`: the query). `page`:
    the built page."""
    if request["uri"] != PATH:
        return failed(NOT_FOUND)
    if request["method"] != METHOD:
        return failed(NOT_ALLOWED)
    given = request["pars"].get("key")
    if not given and key is not None:
        return failed(NO_KEY)
    if not keyed(given, key):
        return failed(WRONG_KEY)
    if not page:
        return failed(NOT_BUILT)
    return Answer(200, "OK", page, PAGE_HEADERS)


def failed(error: Error) -> Answer:
    """The error page of `error`."""
    fields = {"status": error.status, "reason": error.reason, "title": error.title, "text": error.text,
              "hint": error.hint}
    data = TEMPLATE.substitute({name: escape(str(value)) for name, value in fields.items()})
    return Answer(error.status, error.reason, data, {**ERROR_HEADERS, **error.headers})


def respond(response: dict[str, Any], found: Answer) -> dict[str, Any]:
    """Writes `found` into the response dict of the Web Server DAT: status, data and headers."""
    response.update(found.headers)
    response.update({"statusCode": found.status, "statusReason": found.reason, "data": found.data})
    return response
