"""Page `Controls` of the `mapper` COMP: one par per control of the profile, in sections by kind and row."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.pars import CONTROLS_PAGE, sortMapperPages
from littlelib.utils.params.params import sortPage

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.profile import Control
    from littlelib.utils.params.params import ParamManager

KINDS = {"encoder": "Encoders", "fader": "Faders", "button": "Buttons"}
# The pars of the page in order: name, header label (None: the par of a control), separator above.
Layout = dict[str, tuple[str | None, bool]]
Listed = list[tuple[str, str | None, bool]]


def controlPar(control: str) -> str:
    """Name of a control's par on the `Controls` page (`k1` -> `K1`)."""
    return control.capitalize()


def bindExpression(owner: int, path: str, name: str) -> str:
    """`bindExpr` of a control par bound to par `name` of the operator with id `owner` while it is at `path`; else
    None. A rename leaves no error until `opexec_targets` binds again; an id that a reload gave another operator binds
    nothing. No lookup by path: TouchDesigner builds the extension again when an operator appears at a path that a
    bind looked up while the Parameter Execute DAT ran, and the new one has lost the renames it followed."""
    return f"op({owner}).par.{name} if op({owner}) and op({owner}).path == '{path}' else None"


def section(control: Control) -> tuple[str, int]:
    """Controls with the same section sit together on the `Controls` page: the numbered controls of a kind in one row
    of the grid (`k1`..`k8`), or all the named controls of a kind (`solo`, `play`)."""
    return control.kind, control.row if control.name[-1].isdigit() else 0


def buildControls(params: ParamManager, controls: list[Control]) -> None:
    """One Float par per control on the `Controls` page, in profile order, with a header where the kind changes and a
    separator where the section changes. Pars of other controls are removed. A page laid out already is left alone:
    a rebuild resets the labels the binds set, and a frame that changes a par definition stalls about 100 ms."""
    page = params.ensurePage(CONTROLS_PAGE, setToCurrent=False)
    layout = controlLayout(controls)
    listed = [(par.name, par.label if par.style == "Header" else None, par.startSection) for par in page.pars]
    if not laidOut(listed, layout):
        for par in list(page.pars):
            if par.name not in layout:
                par.destroy()
        for name, (label, separated) in layout.items():
            if label is None:
                params.ensureParameter(page, name, "Float", 0.0, startSection=separated)
            else:
                params.ensureParameter(page, name, "Header", label=label, startSection=separated)
        sortPage(page, *layout)
    sortMapperPages(params.ownerComp)


def laidOut(listed: Listed, layout: Layout) -> bool:
    """True when the pars of the page (`listed`: name, label of a header else None, separator above) are those of
    `layout`, in its order."""
    return listed == [(name, label, separated) for name, (label, separated) in layout.items()]


def controlLayout(controls: list[Control]) -> Layout:
    """The pars of the `Controls` page in order. Each with the label of a header (None: the par of a control), and
    whether a separator is drawn above it. A header is named after its label (`Encodershead`); a kind that comes
    back after another kind gets its position too (`Encodershead30`)."""
    layout: Layout = {}
    previous: Control | None = None
    for control in controls:
        if previous is None or previous.kind != control.kind:
            label = KINDS.get(control.kind, control.kind.capitalize())
            name = f"{label.capitalize()}head"
            layout[name if name not in layout else f"{name}{len(layout)}"] = (label, previous is not None)
            previous = None
        layout[controlPar(control.name)] = (None, previous is not None and section(previous) != section(control))
        previous = control
    return layout
