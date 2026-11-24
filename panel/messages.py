"""The messages of a page (`ToHost`) applied to the mapper: drives and the mode, the selection, page turns, parameter
dialogs, previews, drops and edits."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from littlelib.midi.mapper.panel.clipboard import copied
from littlelib.midi.mapper.panel.dialogs import openParameters
from littlelib.midi.mapper.panel.drops import answered, planned
from littlelib.midi.mapper.panel.presets import performed
from littlelib.utils.params.params import setIfChanged

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import (
        Act,
        Drive,
        Switch,
        ToHost,
        ToPage,
        Update,
    )
    from littlelib.midi.mapper.mapper import MapperExt
    from littlelib.midi.mapper.panel.drags import Drags


def selected(panel: COMP) -> list[str]:
    """The controls selected on the panel (`Selected` of `panel`)."""
    return panel.par.Selected.eval().split()


class Messages:
    def __init__(self, ownerComp: COMP, send: Callable[[ToPage], None], state: Callable[[], None], drags: Drags):
        """`send` sends a message to the pages, `state` the state snapshot; `drags` holds what is dragged over the
        panel."""
        self._comp = ownerComp
        self._send, self._state = send, state
        self._drags = drags

    def receive(self, mapper: MapperExt, message: ToHost) -> None:
        """One message of a page. A `preview` is answered with `changes`; an edit is applied."""
        if message["type"] == "drive" or message["type"] == "switch":
            self._perform(mapper, message)
        elif message["type"] == "select":
            setIfChanged(self._comp.par.Selected, "val", " ".join(message["controls"]))
            self._state()
        elif message["type"] == "page":
            mapper.Undo.commit(mapper.Pages.turn(message["step"], extend=True))
        elif message["type"] == "layer":
            setIfChanged(mapper.ownerComp.par.Layer, "val", message["layer"])
        elif message["type"] == "open":
            openParameters(mapper, message["target"], selected(self._comp))
        elif message["type"] == "preview":
            self._send(answered(mapper, message, self._drags.hovered, selected(self._comp)))
        elif message["type"] == "hit":
            mapper.Undo.commit(planned(mapper, *self._drags.landed(message), []))
        elif not performed(mapper, message, self._state):
            self._edit(mapper, message)

    def _perform(self, mapper: MapperExt, message: Drive | Switch) -> None:
        """`switch` sets `Panelmode` of the mapper; `drive` drives a control in `perform`, and in `edit` while `Paneldriveinedit`
        is on (the hit areas of the page drive in `edit`). A preset action it ran sends the state."""
        pars = mapper.ownerComp.par
        if message["type"] == "switch":
            setIfChanged(pars.Panelmode, "val", message["mode"])
        elif pars.Panelmode.eval() == "perform" or pars.Paneldriveinedit.eval():
            mapper.Drive(message["control"], message["value"])
            if mapper.Presets.unsent():
                self._state()

    def _edit(self, mapper: MapperExt, message: Act | Update) -> None:
        """Applies an edit of the map or of a preset; a copy is none. A preset edit also sends the state: the delete
        of a preset that is not current changes no table the panel watches."""
        if copied(mapper, message, selected(self._comp)):
            return
        mapper.Undo.commit(planned(mapper, message, None, selected(self._comp)))
        if message["target"]["kind"] == "preset":
            self._state()
