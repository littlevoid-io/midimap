"""The Python package of `midimap.tox` (`docs/export.md`): the littlelib modules the DATs of the mapper import, under the
private name `PRIVATE`, zipped. No TouchDesigner: the export script (`build.py`) hands in the DAT texts."""
from __future__ import annotations

import ast
import re
import zipfile
from collections.abc import Iterable
from io import BytesIO
from pathlib import Path, PurePosixPath

# The top-level name of the bundled modules; `littlelib` itself may be loaded beside it.
PRIVATE = "_midimap"
SOURCE = "littlelib"
# The Text DAT in `local/modules` of the tox that registers the importer (`importer.py`).
IMPORTER = "midimap_importer"
ZIP = "midimap.zip"
# Files the bundled modules read next to themselves (`Path(__file__).parent`).
RESOURCES = ("midi/mapper/panel/error.html", "midi/mapper/panel/loading.html")
# The private package in place of `littlelib/__init__.py`, which loads every littlelib module and needs `op.LOGGER`.
ROOT = '''"""Littlelib modules of midimap.tox (`midi/mapper/export/bundle.py`)."""
from __future__ import annotations

import logging


def getLogger(name: str | None = None) -> logging.Logger:
    logger = logging.getLogger("midimap")
    return logger.getChild(name) if name else logger
'''
IMPORT_LINE = re.compile(rf"^(\s*(?:from|import)\s+){SOURCE}(?=[.\s])", re.MULTILINE)
PRIVATE_LINE = re.compile(rf"^(?:from|import)\s+{PRIVATE}(?=[.\s])", re.MULTILINE)
# Fixed time stamps: the same sources give the same zip.
STAMP = (1980, 1, 1, 0, 0, 0)


def rename(source: str) -> str:
    """`source` with its littlelib imports under the private name; other text stays."""
    return IMPORT_LINE.sub(rf"\g<1>{PRIVATE}", source)


def embedded(source: str) -> str:
    """The text of a DAT in the tox: renamed, and the importer imported before the first private import."""
    renamed = rename(source)
    first = PRIVATE_LINE.search(renamed)
    if first is None:
        return renamed
    return f"{renamed[:first.start()]}import {IMPORTER}  # registers the importer of {ZIP}\n{renamed[first.start():]}"


def closure(sources: Iterable[str], root: Path) -> set[str]:
    """The littlelib modules `sources` import, directly or through each other (also those under `TYPE_CHECKING`).
    `root`: the littlelib folder."""
    found: set[str] = set()
    pending = [name for source in sources for name in imported(source, root)]
    while pending:
        name = pending.pop()
        if name in found:
            continue
        found.add(name)
        if not package(root, name):
            pending.extend(imported(moduleFile(root, name).read_text(encoding="utf-8"), root))
    return found


def imported(source: str, root: Path) -> set[str]:
    """The littlelib modules one source imports. A name imported from a package must be a module: the bundled
    package inits are empty."""
    names: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names if ours(alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module and ours(node.module):
            names.add(node.module)
            names.update(member(root, node.module, alias.name) for alias in node.names)
    return {name for name in names if name}


def member(root: Path, module: str, name: str) -> str:
    """`module.name` when it is a module; empty for a name of a module. Raises for a name of a package init other
    than the root (`getLogger`)."""
    full = f"{module}.{name}"
    if exists(root, full):
        return full
    if package(root, module) and module != SOURCE:
        raise ValueError(f"from {module} import {name}: names of package inits are not bundled")
    return ""


def ours(name: str) -> bool:
    return name == SOURCE or name.startswith(f"{SOURCE}.")


def parts(name: str) -> list[str]:
    return name.split(".")[1:]


def package(root: Path, name: str) -> bool:
    return root.joinpath(*parts(name)).is_dir()


def moduleFile(root: Path, name: str) -> Path:
    return root.joinpath(*parts(name)).with_suffix(".py")


def exists(root: Path, name: str) -> bool:
    return package(root, name) or moduleFile(root, name).is_file()


def archive(names: Iterable[str], root: Path) -> bytes:
    """The zip of the modules `names` (from `closure`) under the private name, their package inits and
    `RESOURCES`."""
    files = {f"{PRIVATE}/__init__.py": ROOT}
    for name in names:
        held = package(root, name)
        files.update(inits(parts(name), held))
        if not held:
            files[zipPath(*parts(name)) + ".py"] = rename(moduleFile(root, name).read_text(encoding="utf-8"))
    for resource in RESOURCES:
        files[zipPath(resource)] = root.joinpath(resource).read_text(encoding="utf-8")
    return zipped(files)


def inits(names: list[str], held: bool) -> dict[str, str]:
    """Empty inits of the packages that hold the module `names`, and of `names` itself when `held` (a package)."""
    depth = len(names) + 1 if held else len(names)
    return {zipPath(*names[:end], "__init__.py"): "" for end in range(1, depth)}


def zipPath(*names: str) -> str:
    return str(PurePosixPath(PRIVATE, *names))


def zipped(files: dict[str, str]) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as output:
        for path in sorted(files):
            output.writestr(zipfile.ZipInfo(path, STAMP), files[path], zipfile.ZIP_DEFLATED)
    return buffer.getvalue()
