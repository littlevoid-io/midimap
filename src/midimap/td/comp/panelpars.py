"""Pars of the panel (`panel`): its section `Panel` on page `Midimap` (on, open, QR code), and page `Panel`: its mode,
port, key and network access."""
from __future__ import annotations

import secrets
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, get_args

from midimap.core.protocol import Mode
from midimap.td.base.params import sortPage
from midimap.td.comp.help import HELP

if TYPE_CHECKING:
    from midimap.td.base.params import ParamManager

PANEL_PAGE = "Panel"
# The pars of the section `Panel` of page `Midimap`.
START_PARS = ("Panelactive", "Panelopen", "Panelshowqrcode")
# The pars of page `Panel` in order: the panel, the place of its window, the section `Access` (key and network) under
# its header. The rebuild of the page is on page `Dev` (`devpars.py`).
ACCESS_PARS = ("Panelkeyrequired", "Panelkey", "Panelnetworkaccess", "Panelsecure", "Panelwarning", "Panelurl")
PANEL_PARS = ("Panelmode", "Paneldriveinedit", "Panelhardwarepositions", "Panelport", "Panelwidth", "Panelheight",
              "Panelx", "Panely", "Accesshead", *ACCESS_PARS)
# The place of the panel window, in panel units from the bottom left of the primary display: size, least size, position
# (a 1100 x 600 window about centered on a 1920 x 1080 display).
OPEN_SIZE = (1100, 600)
SMALLEST = 200
OPEN_POSITION = (410, 240)
# Pars that are greyed out while their expression is false: they do nothing then.
ACTIVE = "me.par.Panelactive"
NETWORK = f"{ACTIVE} and me.par.Panelnetworkaccess"
PANEL_ENABLED = {
    **dict.fromkeys(("Panelmode", "Panelhardwarepositions", "Panelopen", "Panelwidth", "Panelheight", "Panelx", "Panely",
                     "Panelkeyrequired", "Panelnetworkaccess", "Panelsecure", "Rebuildpanel"), ACTIVE),
    "Paneldriveinedit": f"{ACTIVE} and me.par.Panelmode == 'edit'",
    "Panelkey": f"{ACTIVE} and me.par.Panelkeyrequired",
    "Panelurl": NETWORK,
    "Panelshowqrcode": NETWORK,
}
# The modes of the panel, `edit` (the default) first.
MODES: tuple[Mode, ...] = get_args(Mode)
# The query of an address of the panel: the key while one is required. The host is the last address the Web Server
# DAT of the panel offers: a network address when the machine has one. https while the panel serves TLS
# (`PanelExt.Secure`).
QUERY = "('?key=' + me.par.Panelkey.eval() if me.par.Panelkeyrequired else '')"
# The warning while other machines reach the panel without a key; access stays allowed.
EXPOSED = "Open to the network without a key: anyone who reaches the port drives the panel."
PANEL_WARNING = f"{EXPOSED!r} if {NETWORK} and not me.par.Panelkeyrequired else ''"
PANEL_URL = ("('https' if me.op('panel').Secure else 'http') + "
             "'://%s:%d/' % (me.op('panel').op('webserver').par.localaddress.menuNames[-1], "
             f"int(me.par.Panelport)) + {QUERY} if {NETWORK} else ''")
Ensure = Callable[..., Any]


def startPanel(page: Page, ensure: Ensure) -> None:
    """The section `Panel` of page `Midimap`: the panel on or off, open it, show its QR code."""
    ensure(page, "Panelactive", "Toggle", True, label="Panel Active", help=HELP["Panelactive"])
    ensure(page, "Panelopen", "Pulse", label="Open Panel", help=HELP["Panelopen"])
    ensure(page, "Panelshowqrcode", "Pulse", label="Show Panel QR Code", help=HELP["Panelshowqrcode"])


def buildPanel(params: ParamManager) -> None:
    """Page `Panel`: the mode and port, the place of the window, then the section `Access`. The page title names the
    panel: no header."""
    page = params.ensurePage(PANEL_PAGE, setToCurrent=False)
    ensure = params.ensureParameter
    ensure(page, "Panelmode", "Menu", MODES[0], label="Mode", menuNames=list(MODES),
           menuLabels=[mode.capitalize() for mode in MODES], help=HELP["Panelmode"])
    ensure(page, "Paneldriveinedit", "Toggle", True, label="Drive in Edit", help=HELP["Paneldriveinedit"])
    ensure(page, "Panelhardwarepositions", "Toggle", True, label="Hardware Positions",
           help=HELP["Panelhardwarepositions"])
    ensure(page, "Panelport", "Int", 9981, label="Port", min=1024, max=65535, clampMin=True, clampMax=True,
           help=HELP["Panelport"])
    _place(page, ensure)
    _access(page, ensure)
    sortPage(page, *PANEL_PARS)


def _place(page: Page, ensure: Ensure) -> None:
    """The size and position of the panel window, under a separator."""
    ensure(page, "Panelwidth", "Int", OPEN_SIZE[0], label="Width", min=SMALLEST, clampMin=True, normMin=SMALLEST,
           normMax=3840, startSection=True, help=HELP["Panelwidth"])
    ensure(page, "Panelheight", "Int", OPEN_SIZE[1], label="Height", min=SMALLEST, clampMin=True, normMin=SMALLEST,
           normMax=2160, help=HELP["Panelheight"])
    ensure(page, "Panelx", "Int", OPEN_POSITION[0], label="X", normMin=0, normMax=3840, help=HELP["Panelx"])
    ensure(page, "Panely", "Int", OPEN_POSITION[1], label="Y", normMin=0, normMax=2160, help=HELP["Panely"])


def ensureKey(key: Par) -> None:
    """Makes the key of the panel while it is empty: at `Build`, and at the first start of an exported tox."""
    if not key.eval():
        key.val = secrets.token_urlsafe(12)


def _access(page: Page, ensure: Ensure) -> None:
    """The section `Access`: its header, the key, the network access, HTTPS and the warning; a missing key is made."""
    ensure(page, "Accesshead", "Header", label="Access", startSection=True)
    ensure(page, "Panelkeyrequired", "Toggle", True, label="Key Required", startSection=False,
           help=HELP["Panelkeyrequired"])
    ensureKey(ensure(page, "Panelkey", "String", "", label="Key", help=HELP["Panelkey"]))
    ensure(page, "Panelnetworkaccess", "Toggle", False, label="Network Access", help=HELP["Panelnetworkaccess"])
    ensure(page, "Panelsecure", "Toggle", False, label="HTTPS", help=HELP["Panelsecure"])
    ensure(page, "Panelwarning", "String", defaultExpr=PANEL_WARNING, readOnly=True, label="Warning",
           help=HELP["Panelwarning"])
    ensure(page, "Panelurl", "String", defaultExpr=PANEL_URL, readOnly=True, label="URL", help=HELP["Panelurl"])
