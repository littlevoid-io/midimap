"""The devices and the drivers of the menu `Driver`, the default first, and what they support (`drivers/support.py`).

A device is a folder here, found by its profile: `<id>/profile.tsv`, its driver table `<id>/driver.tsv` and, where
the table cannot express the device, a driver module `<id>/driver.py` with one subclass of `Driver`
(`drivers/driver.py`). Without a module `Driver` runs on its table. After the devices the menu lists `Driver` without a
device."""
from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

from midimap.drivers.driver import Driver
from midimap.drivers.settings import Settings, readSettings

if TYPE_CHECKING:
    from midimap.drivers.support import Support

FOLDER = Path(__file__).parent
PROFILE, TABLE, MODULE = "profile.tsv", "driver.tsv", "driver"
# The device first in the menu where present: the default of `Driver` and of the browser host.
DEFAULT = "lcxl3"
GENERIC = "generic"


def discover(folder: Path) -> dict[str, Driver]:
    """The driver of each device folder of `folder` (one with a profile) by folder name, `DEFAULT` first, then sorted.
    Raises on a device without a driver table."""
    found = sorted((path for path in folder.iterdir() if (path / PROFILE).is_file()),
                   key=lambda path: (path.name != DEFAULT, path.name))
    return {path.name: driver(path) for path in found}


def driver(folder: Path) -> Driver:
    """The subclass of the module of the device in `folder`, else `Driver`, on its table."""
    if not (folder / TABLE).is_file():
        raise ValueError(f"device {folder.name}: {TABLE} is missing")
    module = f"{__package__}.{folder.name}.{MODULE}"
    kind = subclass(importlib.import_module(module)) if coded(module) else Driver
    return kind(readSettings(folder / TABLE))


def subclass(module: ModuleType) -> type[Driver]:
    """The one subclass of `Driver` that `module` defines. Raises on none or several."""
    found = [value for value in vars(module).values()
             if isinstance(value, type) and issubclass(value, Driver) and value.__module__ == module.__name__]
    if len(found) != 1:
        raise ValueError(f"{module.__name__}: {len(found)} subclasses of Driver, not one")
    return found[0]


def coded(module: str) -> bool:
    """Whether the driver module exists. Asked of the import system, not of the folder: in `midimap.tox` the modules
    live in a zip (`export/importer.py`), where a device without a module has no package either."""
    return importlib.util.find_spec(module.rpartition(".")[0]) is not None and importlib.util.find_spec(module) is not None


def profile(device: str) -> Path:
    """The profile file of `device`."""
    return FOLDER / device / PROFILE


DEVICES = discover(FOLDER)
DRIVERS: dict[str, Driver] = {**DEVICES, GENERIC: Driver(Settings(), "Generic (no LEDs)")}
SUPPORTS: dict[str, Support] = {name: entry.SUPPORT for name, entry in DRIVERS.items()}
# The drivers whose encoders switch between positions and ticks.
RELATIVE = tuple(name for name, support in SUPPORTS.items() if support.relative)


def floored() -> dict[str, float]:
    """The kinds with an LED floor on any driver, each with the default of the first driver that has it."""
    floors: dict[str, float] = {}
    for support in SUPPORTS.values():
        for kind, floor in support.floors.items():
            floors.setdefault(kind, floor)
    return floors


FLOORS = floored()


def lit(kind: str) -> tuple[str, ...]:
    """The drivers with an LED floor of `kind`."""
    return tuple(name for name, support in SUPPORTS.items() if kind in support.floors)
