"""A device folder read from its files (`docs/device.md#device-folders`): one of the project's `Devicefolder`, or any
folder `tools.profilecheck` and the conformance tests are given. Its tables are parsed; its `driver.py` runs from its
file, with its `midimap` imports under the name of the running package: `_midimap` in the exported `midimap.tox`
(`docs/dev/touchdesigner-host.md#export`), so `Driver` there is the class the catalog knows."""
from __future__ import annotations

import importlib.util
import re
import sys
from importlib.abc import InspectLoader
from importlib.machinery import ModuleSpec
from pathlib import Path
from types import CodeType, ModuleType

from midimap.core.presets import textCells
from midimap.core.profile import parseProfile
from midimap.drivers.driver import Driver
from midimap.drivers.settings import readSettings

PROFILE, TABLE, MODULE = "profile.tsv", "driver.tsv", "driver"
# The package name the sources import; the running package: `midimap`, or `_midimap` in `midimap.tox`.
SOURCE = "midimap"
ROOT = __name__.partition(".")[0]
IMPORT_LINE = re.compile(rf"^(\s*(?:from|import)\s+){SOURCE}(?=[.\s])", re.MULTILINE)
# The name space of the driver modules run from a file; no folder of this name exists.
LOADED = f"{ROOT}.devices.loaded"


def renamed(source: str, package: str) -> str:
    """`source` with its midimap imports under `package`; other text stays."""
    return IMPORT_LINE.sub(rf"\g<1>{package}", source)


def subclass(module: ModuleType) -> type[Driver]:
    """The one subclass of `Driver` that `module` defines. Raises on none or several."""
    found = [value for value in vars(module).values()
             if isinstance(value, type) and issubclass(value, Driver) and value.__module__ == module.__name__]
    if len(found) != 1:
        raise ValueError(f"{module.__name__}: {len(found)} subclasses of Driver, not one")
    return found[0]


def load(folder: Path) -> Driver:
    """The driver of the device folder `folder`: the subclass of its `driver.py`, else `Driver`, on its table. Raises
    on a missing table, a parse error, or any error of the module."""
    for name in (PROFILE, TABLE):
        if not (folder / name).is_file():
            raise ValueError(f"device {folder.name}: {name} is missing")
    parseProfile(textCells((folder / PROFILE).read_text(encoding="utf-8")))
    script = folder / f"{MODULE}.py"
    kind = subclass(run(script, folder.name)) if script.is_file() else Driver
    return kind(readSettings(folder / TABLE))


def run(script: Path, device: str) -> ModuleType:
    """A new module of `script`, run each call (an edit counts at the next load), in `sys.modules` as
    `<LOADED>.<device>`."""
    loader = FileLoader(script)
    module = importlib.util.module_from_spec(ModuleSpec(f"{LOADED}.{device}", loader, origin=str(script)))
    sys.modules[module.__name__] = module
    loader.exec_module(module)
    return module


class FileLoader(InspectLoader):
    """Loads a module from the file `script`, its midimap imports `renamed` to the running package; no bytecode
    cache beside the file."""

    def __init__(self, script: Path) -> None:
        self._script = script

    def get_source(self, fullname: str) -> str:
        return renamed(self._script.read_text(encoding="utf-8"), ROOT)

    def get_code(self, fullname: str) -> CodeType:
        return compile(self.get_source(fullname), str(self._script), "exec")

    def is_package(self, fullname: str) -> bool:
        return False
