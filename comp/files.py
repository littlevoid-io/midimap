"""Files of the `surface` COMP: file pars stored relative to the project folder, texts written through a temporary
file, and the two files of a preset (`<name>.map.tsv`, `<name>.values.tsv`)."""
from __future__ import annotations

import os
from pathlib import Path

import littlelib.td as td
from littlelib.midi.surface.core.names import SUFFIXES
from littlelib.midi.surface.core.paths import collapsed
from littlelib.midi.surface.core.presets import parseValues, renamedPreset, textCells
from littlelib.midi.surface.core.rows import Row, parseMap
from littlelib.utils.params.params import setIfChanged

# The texts of the map and the values file of a preset; None: no such file.
Texts = tuple[str | None, str | None]


def collapse(par: Par) -> None:
    """Stores a constant file or folder par that is an absolute path inside the project folder relative to it;
    TouchDesigner reads a relative path from the project folder."""
    if par.mode == td.ParMode.CONSTANT:
        setIfChanged(par, "val", collapsed(par.val, td.project.folder))


def readText(path: Path) -> str | None:
    """The text of a file; None when it is missing."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def writeText(path: Path, text: str) -> bool:
    """Writes `text` through `<file>.tmp` and `os.replace` when the file holds another text; True when written."""
    if readText(path) == text:
        return False
    temporary = path.with_name(f"{path.name}.tmp")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temporary, path)
    return True


def presetPaths(folder: Path, name: str) -> list[Path]:
    return [folder / f"{name}{suffix}" for suffix in SUFFIXES]


def readPreset(folder: Path, name: str) -> Texts:
    mapText, valuesText = (readText(path) for path in presetPaths(folder, name))
    return mapText, valuesText


def parsedPreset(folder: Path, name: str) -> tuple[list[Row] | None, dict[str, str]]:
    """The map rows (None: no map file) and the value texts of the preset `name`. Raises OSError, ValueError on a
    file that cannot be read or is invalid."""
    mapText, valuesText = readPreset(folder, name)
    return (None if mapText is None else parseMap(textCells(mapText)),
            {} if valuesText is None else parseValues(valuesText))


def writePreset(folder: Path, name: str, texts: Texts) -> None:
    """Writes the files of `texts` that are not None and differ; creates the folder."""
    folder.mkdir(parents=True, exist_ok=True)
    for path, text in zip(presetPaths(folder, name), texts, strict=True):
        if text is not None:
            writeText(path, text)


def removePreset(folder: Path, name: str) -> None:
    for path in presetPaths(folder, name):
        path.unlink(missing_ok=True)


def movePreset(folder: Path, name: str, new: str) -> None:
    """Renames the files of the preset `name` that exist to `new`."""
    for path, target in zip(presetPaths(folder, name), presetPaths(folder, new), strict=True):
        if path.exists():
            os.replace(path, target)


def renamePreset(folder: Path, name: str, pairs: dict[str, str]) -> bool:
    """Renames the targets of `pairs` (old to new) in both files of the preset `name` (`renamedPreset`) and writes the
    files that change; True when one was written. Raises ValueError on an invalid file or a collision: nothing is
    written then."""
    texts = readPreset(folder, name)
    renamed = renamedPreset(texts[0] or "", texts[1] or "", pairs)
    changed = [(path, text) for path, text, old in zip(presetPaths(folder, name), renamed, texts, strict=True)
               if old is not None and text != old]
    for path, text in changed:
        writeText(path, text)
    return bool(changed)


def renamePresets(folder: Path, names: list[str], pairs: dict[str, str]) -> tuple[list[str], list[str]]:
    """`renamePreset` on each of `names`: the presets written, and those skipped (an invalid file, a collision or a
    write error)."""
    changed, skipped = [], []
    for name in names:
        try:
            if renamePreset(folder, name, pairs):
                changed.append(name)
        except (OSError, ValueError):
            skipped.append(name)
    return changed, skipped
