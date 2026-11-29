"""The devices of the browser host (`bridge.py`): those of `midimap.zip` and the device folders of the app packed beside
them (`devices/<id>/` at the root of the archive, `deviceFolder` of the Vite plugin), merged as TouchDesigner merges
`Devicefolder` (`devices/catalog.py`, `merged`). The page asks for a menu item: `AUTOMATIC` (chosen by the port names
of a scan, `Catalog.choose`) or a device. The device in use sets the driver of the device port and the profile."""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from midimap.core.presets import textCells
from midimap.core.profile import parseProfile
from midimap.devices.catalog import AUTOMATIC, GENERIC, merged

if TYPE_CHECKING:
    from midimap.browser.device import BrowserDevice
    from midimap.core.profile import Control

# The device folders of the app in the unpacked archive: `devices/` beside the package `midimap`.
PROJECT = Path(__file__).parents[2] / "devices"
# The folder of the app's devices as the status names it.
FOLDER = "devices"


class Devices:
    """`choice`: the menu item of the page, `AUTOMATIC` or a device of the catalog, taken at once (raises ValueError on
    another). `used`: the device in use, empty until one is taken; `profile`: its profile (none for `GENERIC`).
    `GENERIC` taken by `AUTOMATIC` (no device found) marks the device port `absent`."""

    def __init__(self, choice: str, project: Path, device: BrowserDevice):
        self.catalog = merged(project)
        menu = (AUTOMATIC, *self.catalog.drivers)
        if choice not in menu:
            raise ValueError(f"device {choice!r} is not one of {menu} (`midimap({{ devices, deviceFolder }})`)")
        self.choice, self.used = choice, ""
        self.profile: list[Control] = []
        self._device = device
        if not self.automatic:
            self.take(choice)

    @property
    def automatic(self) -> bool:
        return self.choice == AUTOMATIC

    def errors(self) -> str:
        """The app's device folders left out, with their errors, for the status (as `MidimapExt.Reload`)."""
        return "; ".join(f"{FOLDER}/{name}: {error}" for name, error in self.catalog.errors.items())

    def choose(self, inputs: list[str], outputs: list[str]) -> bool:
        """Takes the device of `choice` by the port names of a scan; True when the device in use changed."""
        name, _ = self.catalog.choose(self.choice, inputs, outputs)
        return self.take(name)

    def take(self, name: str) -> bool:
        """Makes `name` the device in use: its driver on the device port, its profile. True when it changed."""
        self._device.absent = self.automatic and name == GENERIC
        if name == self.used:
            return False
        self.used = name
        self._device.driver = self.catalog.drivers[name]
        file = self.catalog.profile(name)
        self.profile = parseProfile(textCells(file.read_text(encoding="utf-8"))) if file.is_file() else []
        return True
