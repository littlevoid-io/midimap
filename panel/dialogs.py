"""The parameter dialogs the panel opens: of the operators a target drives (`open` of the protocol)."""
from __future__ import annotations

from typing import TYPE_CHECKING, cast

from littlelib.midi.mapper.core.owners import driven

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.protocol import Target
    from littlelib.midi.mapper.mapper import MapperExt


def openParameters(mapper: MapperExt, target: Target, selected: list[str]) -> None:
    """Opens a floating parameter dialog for each operator the rows of `target` drive, once per operator; the target
    `selection` is the controls of `selected`. Targets whose par is not found open nothing."""
    mapping = mapper.Map
    names = driven(mapping.rows, mapping.auto.groups(), mapping.page(), target, selected)
    found = [cast("Par", par) for name in names if (par := mapping.found.get(name)) is not None]
    pars = [par for par in found if par.valid]
    owners = {par.owner.path: par.owner for par in pars}
    for owner in owners.values():
        owner.openParameters()
