"""The parameter dialogs the screen map opens: of the operators a target drives (`open` of the protocol)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.surface.core.owners import driven

if TYPE_CHECKING:
    from littlelib.midi.surface.core.protocol import Target
    from littlelib.midi.surface.surface import SurfaceExt


def openParameters(surface: SurfaceExt, target: Target, selected: list[str]) -> None:
    """Opens a floating parameter dialog for each operator the rows of `target` drive, once per operator; the target
    `selection` is the controls of `selected`. Targets whose par is not found open nothing."""
    mapping = surface.Map
    names = driven(mapping.rows, mapping.auto.groups(), mapping.page(), target, selected)
    pars = [par for name in names if (par := mapping.targets.get(name)) is not None and par.valid]
    owners = {par.owner.path: par.owner for par in pars}
    for owner in owners.values():
        owner.openParameters()
