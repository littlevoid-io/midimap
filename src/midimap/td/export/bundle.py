"""The Python package of `midimap.tox` (`docs/export.md`): the wheel's files of the TouchDesigner host
(`TOUCHDESIGNER`), under the private name `PRIVATE`, zipped. No TouchDesigner: the export script (`build.py`) hands in
the DAT texts. The wheel (`uv build`) holds every file below `src/midimap` but the toxes; `tree` lists the same files
from the source tree, and a test holds both to one list (`tests/test_export.py`)."""
from __future__ import annotations

import re
import zipfile
from collections.abc import Iterable
from io import BytesIO
from pathlib import Path, PurePosixPath

# The top-level name of the bundled modules; `midimap` itself may be loaded beside it.
PRIVATE = "_midimap"
SOURCE = "midimap"
# The Text DAT in `local/modules` of the tox that registers the importer (`importer.py`).
IMPORTER = "midimap_importer"
ZIP = "midimap.zip"
# The files of the wheel the TouchDesigner host loads: modules, device tables, panel pages. Not the browser host
# (`web/build/sources.ts` packs it), notes or stubs. Paths start at `midimap/`, as in the wheel.
TOUCHDESIGNER = re.compile(rf"^{SOURCE}/(?!browser/)(?:[^/]+/)*[^/]+\.(py|tsv|html)$")
IMPORT_LINE = re.compile(rf"^(\s*(?:from|import)\s+){SOURCE}(?=[.\s])", re.MULTILINE)
PRIVATE_LINE = re.compile(rf"^(?:from|import)\s+{PRIVATE}(?=[.\s])", re.MULTILINE)
INIT = "__init__.py"
# Fixed time stamps: the same sources give the same zip.
STAMP = (1980, 1, 1, 0, 0, 0)


def rename(source: str) -> str:
    """`source` with its midimap imports under the private name; other text stays."""
    return IMPORT_LINE.sub(rf"\g<1>{PRIVATE}", source)


def embedded(source: str) -> str:
    """The text of a DAT in the tox: renamed, and the importer imported before the first private import."""
    renamed = rename(source)
    first = PRIVATE_LINE.search(renamed)
    if first is None:
        return renamed
    return f"{renamed[:first.start()]}import {IMPORTER}  # registers the importer of {ZIP}\n{renamed[first.start():]}"


def touchdesigner(paths: Iterable[str]) -> list[str]:
    """The paths of `paths` (`midimap/...`, of the wheel or of `tree`) the TouchDesigner host loads, sorted."""
    return sorted(path for path in paths if TOUCHDESIGNER.match(path))


def tree(root: Path) -> list[str]:
    """Every file below the midimap folder `root`, as a path of the wheel (`midimap/...`)."""
    return [path.relative_to(root.parent).as_posix() for path in root.rglob("*") if path.is_file()]


def packed(loaded: Iterable[str], root: Path) -> list[str]:
    """The files of the zip: the wheel's TouchDesigner files of `root` but the pages the DATs hold. `loaded`: the
    files of the synced DATs, as wheel paths; their Python files stay (modules import them). Raises for a loaded file
    the wheel lacks."""
    files, held = touchdesigner(tree(root)), set(loaded)
    missing = sorted(held - set(files))
    if missing:
        raise ValueError(f"not in the wheel: {', '.join(missing)}")
    return [path for path in files if path.endswith(".py") or path not in held]


def archive(paths: Iterable[str], root: Path) -> bytes:
    """The zip of `paths` (from `touchdesigner`) under the private name: Python files renamed, an empty package init
    in each folder of a module without one (the namespace packages of the tree; the finder needs an init)."""
    files = {zipPath(path): text(root.parent / path) for path in paths}
    for path in [path for path in files if path.endswith(".py")]:
        for folder in PurePosixPath(path).parents[:-1]:
            files.setdefault(str(folder / INIT), "")
    return zipped(files)


def text(file: Path) -> str:
    content = file.read_text(encoding="utf-8")
    return rename(content) if file.suffix == ".py" else content


def zipPath(path: str) -> str:
    """The zip path of a wheel path: `midimap/...` under `PRIVATE`."""
    return str(PurePosixPath(PRIVATE, PurePosixPath(path).relative_to(SOURCE)))


def zipped(files: dict[str, str]) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as output:
        for path in sorted(files):
            output.writestr(zipfile.ZipInfo(path, STAMP), files[path], zipfile.ZIP_DEFLATED)
    return buffer.getvalue()
