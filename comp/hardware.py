"""Hardware side of the `surface` COMP: the profile, its controls (page `Controls`), the session of control positions and
the device."""
from __future__ import annotations

from typing import TYPE_CHECKING

import littlelib.td as td
from littlelib.midi.surface.comp.controls import buildControls
from littlelib.midi.surface.comp.device import Device
from littlelib.midi.surface.comp.targets import cells
from littlelib.midi.surface.core.profile import Control, parseProfile
from littlelib.midi.surface.core.session import Session
from littlelib.midi.surface.drivers.generic import bySource

if TYPE_CHECKING:
    from littlelib.midi.surface.core.display import Lines
    from littlelib.midi.surface.core.events import Input, State
    from littlelib.midi.surface.drivers.generic import Message, Report
    from littlelib.midi.surface.drivers.settings import Settings
    from littlelib.utils.params.params import ParamManager


class Hardware:
    """`read` parses the tables of the device, `take` makes a profile current, `decode` reads a device message, `show`
    sends the feedback."""

    def __init__(self, ownerComp: COMP, params: ParamManager):
        self._comp = ownerComp
        self._params = params
        self.device = Device(ownerComp)
        # Every row of the profile, fixed kinds too: the rows of `table_state`.
        self.profile: list[Control] = []
        self.controls: list[Control] = []
        self._sources: dict[str, Control] = {}
        self.session = Session([])

    def read(self) -> tuple[list[Control], Settings | None]:
        """The profile (`switch_profile`) and the driver settings; raises ValueError on an invalid table."""
        profile = parseProfile(cells(self._comp.opex("switch_profile").asType(td.DAT)))
        return profile, self.device.driver.settings()

    def take(self, profile: list[Control], controls: list[Control]) -> None:
        """Makes `profile` current: its `controls` get their pars and a new session, which keeps the positions of the
        controls the host cannot set."""
        self.profile, self.controls, self._sources = profile, controls, bySource(controls)
        buildControls(self._params, controls)
        self.session = Session(controls, physical=self.session.physical)

    def decode(self, message: Message) -> Input | Report | None:
        return self.device.driver.current().decode(self._sources, message)

    def show(self, states: list[State], title: Lines) -> None:
        """Sends the states, the title and, with absolute encoders, the encoder positions that changed."""
        syncs = [] if self.device.driver.relative() else self.session.syncs(states)
        self.device.show(self.controls, states, syncs, title)
