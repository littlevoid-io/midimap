"""Files of the `mapper` COMP: file pars stored relative to the project folder, texts written through a temporary
file, and the preset files of a folder (`Files` of `core/storage.py`: `<name>.map.tsv`, `<name>.values.tsv`)."""
from __future__ import annotations

import os
from collections.abc import Callable
from pathlib import Path

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import setIfChanged
from littlelib.midi.mapper.core.names import SUFFIXES
from littlelib.midi.mapper.core.paths import collapsed
from littlelib.midi.mapper.core.storage import Texts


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


class FolderFiles:
    """`Files` in the folder `folder` returns, read at each call: of `Presetfolder` in the mapper (`presetFolder`)."""

    def __init__(self, folder: Callable[[], Path]):
        self._folder = folder

    def names(self) -> list[str]:
        folder = self._folder()
        return os.listdir(folder) if folder.is_dir() else []

    def read(self, name: str) -> Texts:
        mapText, valuesText = (readText(path) for path in self._paths(name))
        return mapText, valuesText

    def write(self, name: str, texts: Texts) -> None:
        self._folder().mkdir(parents=True, exist_ok=True)
        for path, text in zip(self._paths(name), texts, strict=True):
            if text is not None:
                writeText(path, text)

    def remove(self, name: str) -> None:
        for path in self._paths(name):
            path.unlink(missing_ok=True)

    def move(self, name: str, new: str) -> None:
        for path, target in zip(self._paths(name), self._paths(new), strict=True):
            if path.exists():
                os.replace(path, target)

    def _paths(self, name: str) -> list[Path]:
        folder = self._folder()
        return [folder / f"{name}{suffix}" for suffix in SUFFIXES]


def presetFolder(comp: COMP) -> Path:
    """The folder of `Presetfolder`, from the project folder when relative; empty: the project folder."""
    return Path(td.project.folder, comp.par.Presetfolder.eval())
