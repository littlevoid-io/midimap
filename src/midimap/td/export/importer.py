"""Imports a package from zip bytes held in memory (`docs/dev/touchdesigner-host.md#export`): the modules of
`midimap.tox` from the zip in its VFS. `zipimport` takes no `vfs:` path, so a finder first in `sys.meta_path` serves
the names under the private name. Files the modules read next to themselves are written once to a cache folder,
where `__file__` points. Standard library only: the tox copies this file into a Text DAT."""
from __future__ import annotations

import hashlib
import os
import sys
import tempfile
import zipfile
from importlib.abc import InspectLoader, MetaPathFinder
from importlib.machinery import ModuleSpec
from io import BytesIO
from pathlib import Path
from types import CodeType

CACHE = Path(tempfile.gettempdir()) / "midimap"
INIT = "__init__.py"


class ZipFinder(MetaPathFinder, InspectLoader):
    """Finds and loads the modules of one top-level `name` from `data`, a zip with `<name>/...` entries."""

    def __init__(self, data: bytes, name: str, cache: Path) -> None:
        self.name = name
        self.digest = hashlib.sha256(data).hexdigest()
        self.folder = cache / self.digest[:16]
        with zipfile.ZipFile(BytesIO(data)) as archive:
            self._files = {entry: archive.read(entry) for entry in archive.namelist()}

    def find_spec(self, fullname: str, path: object = None, target: object = None) -> ModuleSpec | None:
        entry = self._entry(fullname)
        if entry is None:
            return None
        spec = ModuleSpec(fullname, self, origin=str(self.folder / entry), is_package=entry.endswith(INIT))
        spec.has_location = True
        return spec

    def get_source(self, fullname: str) -> str:
        entry = self._entry(fullname)
        if entry is None:
            raise ImportError(f"{fullname} is not in the zip of {self.name}", name=fullname)
        return self._files[entry].decode("utf-8")

    def get_code(self, fullname: str) -> CodeType:
        """The code `InspectLoader.exec_module` runs in the module."""
        return compile(self.get_source(fullname), str(self.folder / str(self._entry(fullname))), "exec")

    def is_package(self, fullname: str) -> bool:
        return str(self._entry(fullname)).endswith(INIT)

    def extract(self) -> None:
        """Writes the files that are no modules to the cache folder, where missing."""
        for entry, data in self._files.items():
            target = self.folder / entry
            if entry.endswith(".py") or target.is_file():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            partial = target.with_name(f"{target.name}.{os.getpid()}.tmp")
            partial.write_bytes(data)
            os.replace(partial, target)

    def _entry(self, fullname: str) -> str | None:
        if fullname != self.name and not fullname.startswith(f"{self.name}."):
            return None
        base = fullname.replace(".", "/")
        return next((entry for entry in (f"{base}/{INIT}", f"{base}.py") if entry in self._files), None)


def install(data: bytes, name: str, cache: Path = CACHE) -> None:
    """Puts the finder of `data` first in `sys.meta_path`. The same zip installed again: nothing changes. Another zip
    replaces the finder of `name` and drops its loaded modules."""
    finder = ZipFinder(data, name, cache)
    if installed(name) == finder.digest:
        return
    uninstall(name)
    finder.extract()
    sys.meta_path.insert(0, finder)


def installed(name: str) -> str | None:
    """The digest of the zip the finder of `name` serves; None without one. Found by attributes: each tox has its own
    copy of this module, so the class differs."""
    return next((getattr(finder, "digest", None) for finder in sys.meta_path if owns(finder, name)), None)


def owns(finder: object, name: str) -> bool:
    return getattr(finder, "name", None) == name and hasattr(finder, "digest")


def uninstall(name: str) -> None:
    """Removes the finder of `name` and the modules it loaded."""
    sys.meta_path[:] = [finder for finder in sys.meta_path if not owns(finder, name)]
    for module in [module for module in sys.modules if module == name or module.startswith(f"{name}.")]:
        del sys.modules[module]
