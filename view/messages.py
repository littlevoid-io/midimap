"""The messages of a page (`ToHost`) applied to the surface: drives and the mode, the selection, page turns, parameter
dialogs, previews, drops and edits."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.surface.view.drops import answered, planned
from littlelib.midi.surface.view.panels import openParameters
from littlelib.midi.surface.view.presets import performed
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.surface.core.protocol import (
        Act,
        Drive,
        Switch,
        ToHost,
        ToPage,
        Update,
    )
    from littlelib.midi.surface.surface import SurfaceExt
    from littlelib.midi.surface.view.drags import Drags


def selected(view: COMP) -> list[str]:
    """The controls selected on the map (`Selected` of `view`)."""
    return view.par.Selected.eval().split()


class Messages:
    def __init__(self, ownerComp: COMP, send: Callable[[ToPage], None], state: Callable[[], None], drags: Drags):
        """`send` sends a message to the pages, `state` the state snapshot; `drags` holds what is dragged over the
        panel."""
        self._comp = ownerComp
        self._send, self._state = send, state
        self._drags = drags

    def receive(self, surface: SurfaceExt, message: ToHost) -> None:
        """One message of a page. A `preview` is answered with `changes`; an edit is applied."""
        if message["type"] == "drive" or message["type"] == "switch":
            self._perform(surface, message)
        elif message["type"] == "select":
            setIfChanged(self._comp.par.Selected, "val", " ".join(message["controls"]))
            self._state()
        elif message["type"] == "page":
            surface.Undo.commit(surface.Pages.turn(message["step"], extend=True))
        elif message["type"] == "open":
            openParameters(surface, message["target"], selected(self._comp))
        elif message["type"] == "preview":
            self._send(answered(surface, message, self._drags.hovered, selected(self._comp)))
        elif message["type"] == "hit":
            surface.Undo.commit(planned(surface, *self._drags.landed(message), []))
        elif not performed(surface, message, self._state):
            self._edit(surface, message)

    def _perform(self, surface: SurfaceExt, message: Drive | Switch) -> None:
        """`switch` sets `Mode` of the surface; `drive` drives a control in `perform`, and in `edit` while `Editdrive`
        is on (the hit areas of the page drive in `edit`). A preset action it ran sends the state."""
        pars = surface.ownerComp.par
        if message["type"] == "switch":
            setIfChanged(pars.Mode, "val", message["mode"])
        elif pars.Mode.eval() == "perform" or pars.Editdrive.eval():
            surface.Drive(message["control"], message["value"])
            if surface.Presets.unsent():
                self._state()

    def _edit(self, surface: SurfaceExt, message: Act | Update) -> None:
        """Applies an edit of the map or of a preset. A preset edit also sends the state: the delete of a preset that
        is not current changes no table the view watches."""
        surface.Undo.commit(planned(surface, message, None, selected(self._comp)))
        if message["target"]["kind"] == "preset":
            self._state()
