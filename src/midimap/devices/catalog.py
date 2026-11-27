"""The devices and the drivers of the menu `Driver`, the default first, and what they support (`drivers/support.py`).

A device is a folder here, found by its profile: `<id>/profile.tsv`, its driver table `<id>/driver.tsv` and, where
the table cannot express the device, a driver module `<id>/driver.py` with one subclass of `Driver`
(`drivers/driver.py`). Without a module `Driver` runs on its table. After the devices the menu lists `Driver` without a
device. `merged` adds the device folders of a project (`loader.py`): one of a built-in id replaces it."""
from __future__ import annotations

import importlib
import importlib.util
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from midimap.core.candidates import matching
from midimap.core.profile import KINDS
from midimap.devices.loader import MODULE, PROFILE, TABLE, load, subclass
from midimap.drivers.driver import Driver
from midimap.drivers.settings import Settings, readSettings

if TYPE_CHECKING:
    from midimap.drivers.support import Support

FOLDER = Path(__file__).parent
# The device first in the menu where present: the default of the browser host.
DEFAULT = "lcxl3"
GENERIC = "generic"
# The first item of the menu `Driver`, its default: the first device whose ports are present, else `GENERIC`.
AUTOMATIC = "auto"
# The id of a project device: its folder name.
ID = re.compile(r"[a-z0-9]+")


def discover(folder: Path) -> dict[str, Driver]:
    """The driver of each device folder of `folder` (one with a profile) by folder name, `DEFAULT` first, then sorted.
    Raises on a device without a driver table."""
    return {name: driver(folder / name) for name in ordered(devices(folder))}


def devices(folder: Path) -> list[str]:
    """The names of the folders of `folder` with a profile."""
    return [path.name for path in folder.iterdir() if (path / PROFILE).is_file()]


def ordered(names: Iterable[str]) -> list[str]:
    """`DEFAULT` first, then sorted."""
    return sorted(names, key=lambda name: (name != DEFAULT, name))


def driver(folder: Path) -> Driver:
    """The subclass of the module of the built-in device in `folder`, imported by name, else `Driver`, on its table."""
    if not (folder / TABLE).is_file():
        raise ValueError(f"device {folder.name}: {TABLE} is missing")
    module = f"{__package__}.{folder.name}.{MODULE}"
    kind = subclass(importlib.import_module(module)) if coded(module) else Driver
    return kind(readSettings(folder / TABLE))


def coded(module: str) -> bool:
    """Whether the driver module exists. Asked of the import system, not of the folder: in `midimap.tox` the modules
    live in a zip (`export/importer.py`), where a device without a module has no package either."""
    return importlib.util.find_spec(module.rpartition(".")[0]) is not None and importlib.util.find_spec(module) is not None


def profile(device: str) -> Path:
    """The profile file of the built-in `device`."""
    return FOLDER / device / PROFILE


DEVICES = discover(FOLDER)
DRIVERS: dict[str, Driver] = {**DEVICES, GENERIC: Driver(Settings(), "Generic (no LEDs)")}
SUPPORTS: dict[str, Support] = {name: entry.SUPPORT for name, entry in DRIVERS.items()}
# The kinds with an LED floor on any built-in driver, in the order of `KINDS`: one `Ledmin<kind>` each.
LIT = tuple(kind for kind in KINDS if any(kind in support.floors for support in SUPPORTS.values()))


@dataclass(frozen=True)
class Catalog:
    """The drivers of the menu `Driver` by id, in menu order, `GENERIC` last; `folders`: the folder of each device.
    `errors`: the project folders left out, by name, with the error; `replaced`: the project devices that replace a
    built-in one."""

    drivers: dict[str, Driver]
    folders: dict[str, Path]
    errors: dict[str, str] = field(default_factory=dict)
    replaced: tuple[str, ...] = ()

    def profile(self, device: str) -> Path:
        """The profile file of `device`; `GENERIC` has none in its folder."""
        return self.folders.get(device, FOLDER / device) / PROFILE

    def automatic(self, inputs: list[str], outputs: list[str]) -> list[str]:
        """The devices with a port pair among the port names, in menu order; the first is the automatic driver."""
        return matching({name: entry.SUPPORT.naming for name, entry in self.drivers.items()}, inputs, outputs)

    def choose(self, choice: str, inputs: list[str], outputs: list[str]) -> tuple[str, list[str]]:
        """The device of the menu item `choice`, and the other devices found: `AUTOMATIC` takes the first device with
        a port pair, else `GENERIC`; another item is itself. Raises ValueError on an item not in the menu."""
        if choice == AUTOMATIC:
            found = self.automatic(inputs, outputs) or [GENERIC]
            return found[0], found[1:]
        if choice not in self.drivers:
            raise ValueError(f"Driver {choice}: no such device")
        return choice, []


BUILTIN = Catalog(DRIVERS, {name: FOLDER / name for name in DEVICES})


def merged(project: Path) -> Catalog:
    """The built-in devices and those of the folder `project` (missing: none), sorted as `discover` sorts; a project
    device replaces a built-in one of its id. A project folder that fails to load is left out, with its error."""
    loaded, errors = projectDevices(project)
    drivers = {**DEVICES, **loaded}
    folders = {**BUILTIN.folders, **{name: project / name for name in loaded}}
    menu = {**{name: drivers[name] for name in ordered(drivers)}, GENERIC: DRIVERS[GENERIC]}
    return Catalog(menu, folders, errors, tuple(sorted(set(loaded) & set(DEVICES))))


def projectDevices(project: Path) -> tuple[dict[str, Driver], dict[str, str]]:
    """The drivers of the device folders of `project` by id, and the errors of those that fail by folder name: an id
    not of lowercase letters and digits, or one of a menu item without a device (`AUTOMATIC`, `GENERIC`), too."""
    loaded: dict[str, Driver] = {}
    errors: dict[str, str] = {}
    for name in sorted(devices(project)) if project.is_dir() else []:
        try:
            if not ID.fullmatch(name) or name in (AUTOMATIC, GENERIC):
                raise ValueError(f"device {name}: the id is not lowercase letters and digits, or is reserved")
            loaded[name] = load(project / name)
        except Exception as error:
            errors[name] = str(error) or type(error).__name__
    return loaded, errors
