"""The drivers of the catalog (`drivers/catalog.py`) and what each supports (`SUPPORT`): relative encoders, LED floors,
port naming; the default first. The pars of the COMP made from it: `test_support.py`."""
from __future__ import annotations

from midimap.drivers.catalog import DEFAULT, FLOORS, RELATIVE, SUPPORTS, lit
from midimap.drivers.generic import Generic
from midimap.drivers.support import Support


def test_only_the_xl3_has_relative_encoders_and_led_floors() -> None:
    assert (RELATIVE, lit("encoder"), lit("button"), lit("fader")) == (("lcxl3",), ("lcxl3",), ("lcxl3",), ())
    assert FLOORS == {"encoder": 0.15, "button": 0.15}
    assert Generic.SUPPORT == Support("Generic (no LEDs)")


def test_the_default_driver_comes_first_and_only_it_finds_its_ports_by_name() -> None:
    assert next(iter(SUPPORTS)) == "lcxl3"
    assert DEFAULT.naming is not None and DEFAULT.naming.token == "LCXL3"
    assert SUPPORTS["generic"].naming is None
