"""Page `Controls` of the `surface` COMP: one par per control of the profile, in sections by kind and row."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.utils.params.params import sortPage, sortPages

if TYPE_CHECKING:
    from littlelib.midi.surface.core.profile import Control
    from littlelib.utils.params.params import ParamManager

CONTROLS_PAGE = "Controls"
KINDS = {"encoder": "Encoders", "fader": "Faders", "button": "Buttons"}


def controlPar(control: str) -> str:
    """Name of a control's par on the `Controls` page (`k1` -> `K1`)."""
    return control.capitalize()


def section(control: Control) -> tuple[str, int]:
    """Controls with the same section sit together on the `Controls` page: the numbered controls of a kind in one row
    of the grid (`k1`..`k8`), or all the named controls of a kind (`solo`, `play`)."""
    return control.kind, control.row if control.name[-1].isdigit() else 0


def buildControls(params: ParamManager, controls: list[Control]) -> None:
    """One Float par per control on the `Controls` page, in profile order, with a header where the kind changes and a
    separator where the section changes. Pars of other controls are removed."""
    page = params.ensurePage(CONTROLS_PAGE, setToCurrent=False)
    layout = controlLayout(controls)
    for par in list(page.pars):
        if par.name not in layout:
            par.destroy()
    for name, (label, separated) in layout.items():
        if label is None:
            params.ensureParameter(page, name, "Float", 0.0, startSection=separated)
        else:
            params.ensureParameter(page, name, "Header", label=label, startSection=separated)
    sortPage(page, *layout)
    sortPages(params.ownerComp, "Surface", CONTROLS_PAGE)


def controlLayout(controls: list[Control]) -> dict[str, tuple[str | None, bool]]:
    """The pars of the `Controls` page in order. Each with the label of a header (None: the par of a control), and
    whether a separator is drawn above it."""
    layout: dict[str, tuple[str | None, bool]] = {}
    previous: Control | None = None
    for control in controls:
        if previous is None or previous.kind != control.kind:
            layout[f"Kind{len(layout)}"] = (KINDS.get(control.kind, control.kind.capitalize()), previous is not None)
            previous = None
        layout[controlPar(control.name)] = (None, previous is not None and section(previous) != section(control))
        previous = control
    return layout
