"""The port pairs that may be the device, by the `Naming` of its driver (`drivers/support.py`), in the order
`detection.py` tries them."""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from midimap.drivers.support import Naming

# An in and an out port name.
Pair = tuple[str, str]
# A candidate port: its unit, its role (the index of the first role its name has; no role: after the last), its name.
Candidate = tuple[int, int, str]
IN, OUT = 0, 1


def pairs(naming: Naming, inputs: list[str], outputs: list[str]) -> list[Pair]:
    """The in and out pairs of one unit each, the lowest unit first; within a unit the pairs of one role first, by
    role, then the others by the sum of their roles, the better in port first. Ports without the token or with an
    excluded text are no candidates."""
    found = [(unit, inRole, outRole, inName, outName)
             for unit, inRole, inName in candidates(naming, inputs, IN)
             for outUnit, outRole, outName in candidates(naming, outputs, OUT) if outUnit == unit]
    found.sort(key=lambda pair: (pair[0], pair[1] != pair[2], pair[1] + pair[2], pair[1]))
    return [(pair[3], pair[4]) for pair in found]


def matching(namings: Mapping[str, Naming | None], inputs: list[str], outputs: list[str]) -> list[str]:
    """The devices of `namings` (by id, in order) with a port pair among the port names: the automatic driver
    (`Driver` `auto`) takes the first. A device without naming never matches."""
    return [device for device, naming in namings.items() if naming is not None and pairs(naming, inputs, outputs)]


def candidates(naming: Naming, names: list[str], side: int) -> list[Candidate]:
    """The ports of `names` (`side`: `IN` or `OUT`) with the token as a whole word, without an excluded text. A
    number after the token is the unit (`LCXL3 1`); without one the unit is 0 (`Minilab3`)."""
    token = re.compile(rf"\b{re.escape(naming.token)}(?: (\d+))?\b")
    matches = [(token.search(name), name) for name in names]
    return [(int(match[1] or 0), role(naming, name, side), name) for match, name in matches
            if match and not any(text in name for text in naming.excluded)]


def role(naming: Naming, name: str, side: int) -> int:
    """The index of the first role whose text of `side` the port `name` has; no role: the number of roles."""
    return next((index for index, texts in enumerate(naming.roles) if texts[side] in name), len(naming.roles))
