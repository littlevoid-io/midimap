"""Access to the panel (`panel/access.py`): status and page of each HTTP request, and the key of a socket."""
from __future__ import annotations

from typing import Any

import pytest

from midimap.td.panel.access import (
    NO_KEY,
    NOT_ALLOWED,
    NOT_BUILT,
    NOT_FOUND,
    OPEN,
    WRONG_KEY,
    answer,
    failed,
    keyed,
    respond,
    socketKey,
)

KEY = "test-key-0123456789"
PAGE = "<!doctype html><title>map</title>"


def request(uri: str = "/", method: str = "GET", **pars: str) -> dict[str, Any]:
    return {"method": method, "uri": uri, "pars": pars, "clientAddress": "127.0.0.1:50000", "data": b""}


def test_the_page_with_the_key() -> None:
    found = answer(request(key=KEY), KEY, PAGE)
    assert (found.status, found.reason, found.data) == (200, "OK", PAGE)
    assert found.headers == {"content-type": "text/html", "Cache-Control": "no-store"}


@pytest.mark.parametrize(("sent", "error"), [
    (request(), NO_KEY),
    (request(key=""), NO_KEY),
    (request(key="wrong"), WRONG_KEY),
    (request(key=KEY[:-1]), WRONG_KEY),
    (request(key=KEY + "x"), WRONG_KEY),
    (request(key=KEY.upper()), WRONG_KEY),
    (request(key="schlüssel"), WRONG_KEY),
    (request("/favicon.ico", key=KEY), NOT_FOUND),
    (request("/panel.html"), NOT_FOUND),
    (request(method="POST", key=KEY), NOT_ALLOWED),
    (request(method="HEAD"), NOT_ALLOWED),
])
def test_errors(sent: dict[str, Any], error: Any) -> None:
    found = answer(sent, KEY, PAGE)
    assert (found.status, found.reason) == (error.status, error.reason)
    assert error.title in found.data
    assert KEY not in found.data
    assert PAGE not in found.data


def test_no_key_is_right_while_the_session_has_none() -> None:
    assert answer(request(key=""), "", PAGE).status == 403
    assert not keyed("", "")
    assert not keyed(None, "")


def test_no_key_is_required_without_a_key() -> None:
    assert answer(request(), None, PAGE).status == 200
    assert answer(request(key="any"), None, PAGE).status == 200
    assert answer(request("/panel.html"), None, PAGE).status == 404
    assert keyed(None, None)
    assert keyed("any", None)


def test_a_missing_page_is_a_server_error_after_the_key() -> None:
    assert answer(request(key=KEY), KEY, "").status == NOT_BUILT.status == 500
    assert answer(request(), KEY, "").status == 403
    assert "Rebuildpanel" in answer(request(key=KEY), KEY, "").data


def test_the_error_page_is_self_contained() -> None:
    found = failed(WRONG_KEY)
    assert found.headers["Cache-Control"] == "no-store"
    assert found.headers["Content-Security-Policy"].startswith("default-src 'none'")
    assert found.headers["content-type"] == "text/html; charset=utf-8"
    for external in ("http:", "https:", "//", "<script", "<link", "@import", "url(", "$"):
        assert external not in found.data.replace("<!doctype html>", "")


def test_the_error_page_says_how_to_open_the_map() -> None:
    for error in (NO_KEY, WRONG_KEY, NOT_FOUND, NOT_ALLOWED):
        assert error.hint == OPEN
        assert "Open (Panelopen)" in failed(error).data
    for name in ("Panelurl", "Panelshowqrcode", "Panelnetworkaccess"):
        assert name in OPEN


def test_405_names_the_method() -> None:
    assert failed(NOT_ALLOWED).headers["Allow"] == "GET"


def test_respond_fills_the_response_dict() -> None:
    response = respond({"statusCode": 404}, failed(NOT_FOUND))
    assert (response["statusCode"], response["statusReason"]) == (404, "Not Found")
    assert response["Cache-Control"] == "no-store"
    assert "Not found" in response["data"]


@pytest.mark.parametrize(("uri", "key"), [
    (f"/?key={KEY}", KEY),
    (f"/?a=1&key={KEY}", KEY),
    ("/", None),
    ("/?key=", None),
    (f"/?key={KEY}&key=other", None),
])
def test_socket_key(uri: str, key: str | None) -> None:
    assert socketKey(uri) == key


def test_keyed() -> None:
    assert keyed(KEY, KEY)
    assert not keyed(None, KEY)
    assert not keyed(KEY[:-1], KEY)
    assert not keyed("é", KEY)
