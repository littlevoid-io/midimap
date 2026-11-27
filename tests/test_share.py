"""The QR code window of the panel (`panel/share.py`) on a stand-in for `window_qr`: it closes once `Panelurl` is
empty (`Panelactive` or `Panelnetworkaccess` off)."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.panel.share import Share

import __main__


class Window:
    """`winopen` and `winclose` record their pulses and set `isOpen`."""

    def __init__(self, isOpen: bool):
        self.isOpen = isOpen
        self.pulses: list[str] = []
        self.par = SimpleNamespace(winopen=SimpleNamespace(pulse=lambda: self.pulse("winopen", True)),
                                   winclose=SimpleNamespace(pulse=lambda: self.pulse("winclose", False)))

    def asType(self, kind: object) -> Window:
        return self

    def pulse(self, name: str, isOpen: bool) -> None:
        self.pulses.append(name)
        self.isOpen = isOpen


@pytest.fixture
def lent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "windowCOMP", Window, raising=False)


def share(window: Window, url: str) -> Share:
    return Share(cast("COMP", SimpleNamespace(opex=lambda name: window)), lambda: url)


@pytest.mark.parametrize(("isOpen", "url", "pulses"), [
    (True, "", ["winclose"]),
    (True, "http://192.168.0.2:9980/", []),
    (False, "", []),
])
def test_close_closes_an_open_window_once_the_address_is_empty(lent: None, isOpen: bool, url: str,
                                                               pulses: list[str]) -> None:
    window = Window(isOpen)
    share(window, url).close()
    assert window.pulses == pulses
    assert window.isOpen == (isOpen and bool(url))


def test_show_opens_the_window_only_with_an_address(lent: None) -> None:
    window = Window(False)
    share(window, "").show()
    assert window.pulses == []
    share(window, "http://192.168.0.2:9980/").show()
    assert window.pulses == ["winopen"]
