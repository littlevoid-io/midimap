"""Page `Panel` of the `mapper` COMP: the panel (`panel`), its mode, port, key and network access."""
from __future__ import annotations

import secrets
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, get_args

from littlelib.midi.mapper.comp.help import HELP
from littlelib.midi.mapper.core.protocol import Mode
from littlelib.utils.params.params import sortPage

if TYPE_CHECKING:
    from littlelib.utils.params.params import ParamManager

PANEL_PAGE = "Panel"
# The pars of the page in order: the panel, then the section `Access` (key and network) under its header.
ACCESS_PARS = ("Panelkeyrequired", "Panelkey", "Panelnetworkaccess", "Panelurl", "Panelshowqrcode")
PANEL_PARS = ("Panelactive", "Panelmode", "Paneldriveinedit", "Panelhardwarepositions", "Panelport", "Panelopen",
              "Accesshead", *ACCESS_PARS)
# Pars that are greyed out while their expression is false: they do nothing then.
ACTIVE = "me.par.Panelactive"
NETWORK = f"{ACTIVE} and me.par.Panelnetworkaccess"
PANEL_ENABLED = {
    **dict.fromkeys(("Panelmode", "Panelhardwarepositions", "Panelopen", "Panelkeyrequired", "Panelnetworkaccess"),
                    ACTIVE),
    "Paneldriveinedit": f"{ACTIVE} and me.par.Panelmode == 'edit'",
    "Panelkey": f"{ACTIVE} and me.par.Panelkeyrequired",
    "Panelurl": NETWORK,
    "Panelshowqrcode": NETWORK,
}
# The modes of the panel, `edit` (the default) first.
MODES: tuple[Mode, ...] = get_args(Mode)
# The query of an address of the panel: the key while one is required. The host is the last address the Web Server
# DAT of the panel offers: a network address when the machine has one.
QUERY = "('?key=' + me.par.Panelkey.eval() if me.par.Panelkeyrequired else '')"
PANEL_URL = ("'http://%s:%d/' % (me.op('panel').op('webserver').par.localaddress.menuNames[-1], "
             f"int(me.par.Panelport)) + {QUERY} if {NETWORK} else ''")
Ensure = Callable[..., Any]


def buildPanel(params: ParamManager) -> None:
    """Page `Panel`: the panel and its mode, then the section `Access`. The page title names the panel: no header."""
    page = params.ensurePage(PANEL_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    ensure(page, "Panelactive", "Toggle", True, label="Active", help=HELP["Panelactive"])
    ensure(page, "Panelmode", "Menu", MODES[0], label="Mode", menuNames=list(MODES),
           menuLabels=[mode.capitalize() for mode in MODES], help=HELP["Panelmode"])
    ensure(page, "Paneldriveinedit", "Toggle", True, label="Drive in Edit", help=HELP["Paneldriveinedit"])
    ensure(page, "Panelhardwarepositions", "Toggle", True, label="Hardware Positions",
           help=HELP["Panelhardwarepositions"])
    ensure(page, "Panelport", "Int", 9981, label="Port", min=1024, max=65535, clampMin=True, clampMax=True,
           help=HELP["Panelport"])
    ensure(page, "Panelopen", "Pulse", label="Open", help=HELP["Panelopen"])
    _access(page, ensure)
    sortPage(page, *PANEL_PARS)


def _access(page: Page, ensure: Ensure) -> None:
    """The section `Access`: its header, the key and the network access; a missing key is made."""
    ensure(page, "Accesshead", "Header", label="Access", startSection=True)
    ensure(page, "Panelkeyrequired", "Toggle", True, label="Key Required", startSection=False,
           help=HELP["Panelkeyrequired"])
    key = ensure(page, "Panelkey", "String", "", label="Key", help=HELP["Panelkey"])
    if not key.eval():
        key.val = secrets.token_urlsafe(12)
    ensure(page, "Panelnetworkaccess", "Toggle", False, label="Network Access", help=HELP["Panelnetworkaccess"])
    ensure(page, "Panelurl", "String", defaultExpr=PANEL_URL, readOnly=True, label="URL", help=HELP["Panelurl"])
    ensure(page, "Panelshowqrcode", "Pulse", label="Show QR Code", help=HELP["Panelshowqrcode"])
