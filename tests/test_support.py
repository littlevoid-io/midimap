"""The driver settings of the `midimap` COMP from what the driver in use supports (`SUPPORT`): they enable from it,
the LED pars default to its floors, the menu `Driver` starts with `auto`, and the device in use (`Driverused`) gives
the profile; `auto` without a device is missing (`Driver.missing`). The catalog itself: `test_catalog.py`; project devices and `auto`: `test_project_devices.py`."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

import pytest  # type: ignore[import-not-found]

import __main__
from midimap.devices.catalog import AUTOMATIC, BUILTIN, DEVICES, SUPPORTS
from midimap.drivers.settings import Settings
from midimap.td.comp.driver import Driver
from midimap.td.comp.help import HELP
from midimap.td.comp.pagepars import DEVICE_PARS, FLOOR, LED_PARS, PROFILE
from midimap.td.comp.pars import outdated

from .stand_ins import ParMode, Value
from .test_pars import builtPages

BUILTIN_DRIVER = "me.op('in_driver').numRows == 0"
MINILAB = ["Minilab3", "MIDIIN2 (Minilab3)"], ["Minilab3", "MIDIOUT2 (Minilab3)"]


def test_driver_settings_enable_from_what_the_driver_in_use_supports() -> None:
    params = builtPages()
    enabled = {name: params.ownerComp.par[name].enableExpr for name in ("Relativeencoders", *LED_PARS.values())}
    assert enabled == {"Relativeencoders": f"me.ext.MidimapExt.Support().relative and {BUILTIN_DRIVER}",
                       **{name: f"{kind!r} in me.ext.MidimapExt.Support().floors and {BUILTIN_DRIVER}"
                          for kind, name in LED_PARS.items()}}


def test_the_menu_starts_with_auto_its_default_then_the_devices_then_generic() -> None:
    params = builtPages()
    driver = params.ownerComp.par["Driver"]
    assert (params.made["Driver"][0], driver.default, driver.val) == ("Menu", AUTOMATIC, "key")
    assert list(driver.menuNames) == [AUTOMATIC, *DEVICES, "generic"]
    assert list(driver.menuLabels) == ["Automatic", *(SUPPORTS[name].label for name in driver.menuNames[1:])]
    assert (driver.menuLabels[1], driver.menuLabels[-1]) == ("Launch Control XL 3", "Generic (no LEDs)")
    assert params.made["Driverused"][1]["readOnly"] is True


def test_led_pars_and_the_profile_default_to_the_driver_in_use() -> None:
    params = builtPages()
    assert LED_PARS == {"encoder": "Ledminencoder", "button": "Ledminbutton"}
    assert PROFILE == "me.ext.MidimapExt.ProfileFile()"
    assert {name: params.ownerComp.par[name].defaultExpr for name in ("Profile", *LED_PARS.values())} == {
        "Profile": PROFILE, **{name: FLOOR.format(kind=kind) for kind, name in LED_PARS.items()}}
    assert FLOOR.format(kind="button") == "me.ext.MidimapExt.Support().floors.get('button', 0.0)"
    assert all(params.ownerComp.par[name].defaultMode == ParMode.EXPRESSION for name in ("Profile", *LED_PARS.values()))


def test_help_of_the_device_settings_names_no_device() -> None:
    assert all("XL3" not in HELP[name] and "Launch" not in HELP[name] for name in DEVICE_PARS)
    assert all(HELP[name].startswith("On supported devices only.") for name in DEVICE_PARS[2:])


def comp(driver: str, relative: bool = False) -> SimpleNamespace:
    """A COMP with `driver` in `Driver`, a table-free `in_driver`, the device folder `devices` of the repo."""
    names = ("Driver", "Driverused", "Relativeencoders", "Devicefolder")
    return SimpleNamespace(par=SimpleNamespace(**dict(zip(names, map(Value, (driver, "", relative, "devices")),
                                                          strict=True))))


@pytest.fixture
def ports(monkeypatch: pytest.MonkeyPatch) -> None:
    """TouchDesigner sees the ports of a MiniLab 3."""
    monkeypatch.setattr(__main__, "sysinfo", SimpleNamespace(MIDIInputs=MINILAB[0], MIDIOutputs=MINILAB[1]),
                        raising=False)


def used(driver: str, relative: bool = False) -> Driver:
    """`Driver` of a COMP after `resolve`."""
    found = Driver(cast("COMP", comp(driver, relative)))
    found.resolve()
    return found


@pytest.mark.usefixtures("ports")
def test_auto_uses_the_device_whose_ports_are_present_and_the_profile_follows() -> None:
    found = used(AUTOMATIC)
    assert found.current() is DEVICES["minilab3"] and found.support() is SUPPORTS["minilab3"]
    assert found.profile() == BUILTIN.profile("minilab3").as_posix()
    assert used("mpd218").current() is DEVICES["mpd218"]


def test_auto_without_a_device_is_missing_unlike_generic_chosen_or_a_table_on_in_driver(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(__main__, "sysinfo", SimpleNamespace(MIDIInputs=[], MIDIOutputs=[]), raising=False)
    found = used(AUTOMATIC)
    assert found.support() is SUPPORTS["generic"] and found.missing()
    found.configure(Settings())
    assert not found.missing() and not used("generic").missing()


@pytest.mark.usefixtures("ports")
def test_auto_with_a_device_is_not_missing() -> None:
    assert not used(AUTOMATIC).missing()


@pytest.mark.usefixtures("ports")
def test_relative_encoders_count_only_on_a_driver_that_supports_them() -> None:
    assert (used("lcxl3", True).relative(), used("generic", True).relative()) == (True, False)


def test_a_comp_saved_before_the_device_folder_reconnect_or_auto_builds_its_pages_at_start() -> None:
    menu = SimpleNamespace(menuNames=[AUTOMATIC, "lcxl3"])
    pars = SimpleNamespace(Driver=menu, Devicefolder=Value(""), Driverused=Value(""), Autoreconnect=Value(""),
                           Dropoperator=Value(""), Undovalues=Value(""),
                           Dropinsequence=Value(""), Encodersteps=Value(""),
                           Encoderstepthreshold=Value(""), Encodertogglethreshold=Value(""))
    current = SimpleNamespace(par=pars)
    assert not outdated(cast("COMP", current))
    for missing in ("Devicefolder", "Driverused", "Autoreconnect", "Dropoperator"):
        delattr(current.par, missing)
        assert outdated(cast("COMP", current))
        setattr(current.par, missing, Value(""))
    menu.menuNames = ["lcxl3"]
    assert outdated(cast("COMP", current))
