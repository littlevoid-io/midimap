"""The driver settings of the `midimap` COMP from what each driver supports (`SUPPORT`): they enable from it, the LED
pars come from its floors, and the device of `Driver` gives the profile. The catalog itself: `test_catalog.py`."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

from midimap.comp.driver import Driver
from midimap.comp.help import HELP
from midimap.comp.pagepars import DEVICE_PARS, LED_PARS, PROFILE

from .stand_ins import Value
from .test_pars import builtPages

SUPPORTED = "me.par.Driver.eval() in ('lcxl3',) and me.op('in_driver').numRows == 0"


def test_driver_settings_enable_from_what_each_driver_supports() -> None:
    params = builtPages()
    enabled = {params.ownerComp.par[name].enableExpr for name in ("Relativeencoders", *LED_PARS.values())}
    assert enabled == {SUPPORTED}
    assert params.made["Driver"][1]["menuLabels"] == ["Launch Control XL 3", "Generic (no LEDs)"]
    assert params.made["Driver"][1]["menuNames"] == ["lcxl3", "generic"]


def test_led_pars_come_from_the_floors_of_the_drivers() -> None:
    assert LED_PARS == {"encoder": "Ledminencoder", "button": "Ledminbutton"}


def test_the_profile_is_that_of_the_device_driver_names() -> None:
    assert PROFILE == "me.fileFolder + '/devices/' + me.par.Driver.eval() + '/profile.tsv'"


def test_help_of_the_device_settings_names_no_device() -> None:
    assert all("XL3" not in HELP[name] and "Launch" not in HELP[name] for name in DEVICE_PARS)
    assert all(HELP[name].startswith("On supported devices only.") for name in DEVICE_PARS[1:])


def relative(driver: str) -> bool:
    """`Driver.relative` of a COMP with `Relativeencoders` on and `driver` in use, without a table on `in_driver`."""
    comp = SimpleNamespace(par=SimpleNamespace(Driver=Value(driver), Relativeencoders=Value(True)))
    return Driver(cast("COMP", comp)).relative()


def test_relative_encoders_count_only_on_a_driver_that_supports_them() -> None:
    assert (relative("lcxl3"), relative("generic")) == (True, False)
