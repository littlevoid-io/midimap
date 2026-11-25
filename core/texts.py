"""The texts of preset files through the `Files` port (`docs/presets.md`): parsed, and renamed (`docs/renames.md`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.presets import parseValues, renamedPreset, textCells
from littlelib.midi.mapper.core.rows import Row, parseMap

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.storage import Files


def parsedPreset(files: Files, name: str) -> tuple[list[Row] | None, dict[str, str]]:
    """The map rows (None: no map file) and the value texts of the preset `name`. Raises OSError, ValueError on a
    file that cannot be read or is invalid."""
    mapText, valuesText = files.read(name)
    return (None if mapText is None else parseMap(textCells(mapText)),
            {} if valuesText is None else parseValues(valuesText))


def renamePreset(files: Files, name: str, pairs: dict[str, str]) -> bool:
    """Renames the targets of `pairs` (old to new) in both files of the preset `name` (`renamedPreset`) and writes the
    files that change; True when one was written. Raises ValueError on an invalid file or a collision: nothing is
    written then."""
    texts = files.read(name)
    renamed = renamedPreset(texts[0] or "", texts[1] or "", pairs)
    mapText, valuesText = (None if old is None or text == old else text for text, old in zip(renamed, texts, strict=True))
    if mapText is None and valuesText is None:
        return False
    files.write(name, (mapText, valuesText))
    return True


def renamePresets(files: Files, names: list[str], pairs: dict[str, str]) -> tuple[list[str], list[str]]:
    """`renamePreset` on each of `names`: the presets written, and those skipped (an invalid file, a collision or a
    write error)."""
    changed, skipped = [], []
    for name in names:
        try:
            if renamePreset(files, name, pairs):
                changed.append(name)
        except (OSError, ValueError):
            skipped.append(name)
    return changed, skipped
