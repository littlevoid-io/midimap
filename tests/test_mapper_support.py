"""What each mapper driver supports (`SUPPORT`): the driver settings of the `mapper` COMP enable from it, and the
default driver gives the default profile; a driver with `naming` finds its ports."""
from __future__ import annotations

from types import SimpleNamespace
from typing import cast

from littlelib.midi.mapper.comp.driver import Driver
from littlelib.midi.mapper.comp.help import HELP
from littlelib.midi.mapper.comp.pagepars import DEVICE_PARS, LED_PARS, PROFILE
from littlelib.midi.mapper.drivers.catalog import (
    DEFAULT,
    FLOORS,
    RELATIVE,
    SUPPORTS,
    lit,
)
from littlelib.midi.mapper.drivers.generic import Generic
from littlelib.midi.mapper.drivers.support import Support
from stand_ins import Value
from test_mapper_pars import builtPages

SUPPORTED = "me.par.Driver.eval() in ('lcxl3',) and me.op('in_driver').numRows == 0"


def test_driver_settings_enable_from_what_each_driver_supports() -> None:
    params = builtPages()
    enabled = {params.ownerComp.par[name].enableExpr for name in ("Relativeencoders", *LED_PARS.values())}
    assert enabled == {SUPPORTED}
    assert (RELATIVE, lit("encoder"), lit("button"), lit("fader")) == (("lcxl3",), ("lcxl3",), ("lcxl3",), ())
    assert params.made["Driver"][1]["menuLabels"] == ["Launch Control XL 3", "Generic (no LEDs)"]
    assert params.made["Driver"][1]["menuNames"] == ["lcxl3", "generic"]


def test_led_pars_come_from_the_floors_of_the_drivers() -> None:
    assert LED_PARS == {"encoder": "Ledminencoder", "button": "Ledminbutton"}
    assert FLOORS == {"encoder": 0.15, "button": 0.15}
    assert Generic.SUPPORT == Support("Generic (no LEDs)")


def test_the_default_driver_gives_the_default_profile_and_only_it_finds_its_ports() -> None:
    assert next(iter(SUPPORTS)) == "lcxl3"
    assert DEFAULT.naming is not None and DEFAULT.naming.token == "LCXL3"
    assert SUPPORTS["generic"].naming is None
    assert PROFILE == "op.LITTLELIB.fileFolder + '/midi/mapper/profiles/lcxl3.tsv'"


def test_help_of_the_device_settings_names_no_device() -> None:
    assert all("XL3" not in HELP[name] and "Launch" not in HELP[name] for name in DEVICE_PARS)
    assert all(HELP[name].startswith("On supported devices only.") for name in DEVICE_PARS[1:])


def relative(driver: str) -> bool:
    """`Driver.relative` of a COMP with `Relativeencoders` on and `driver` in use, without a table on `in_driver`."""
    comp = SimpleNamespace(par=SimpleNamespace(Driver=Value(driver), Relativeencoders=Value(True)))
    return Driver(cast("COMP", comp)).relative()


def test_relative_encoders_count_only_on_a_driver_that_supports_them() -> None:
    assert (relative("lcxl3"), relative("generic")) == (True, False)
