"""The port of the panel when another program serves it: a second `midimap` COMP in another TouchDesigner, as every one
starts on the same default. A Web Server DAT that starts on a served port shows no error and takes the port from the
other; the one that lost it gets no requests, and its browser loads the page of the other. So `webserver` starts only
once `PanelExt.Serving` is set (its `active` expression), and that is set after the port was found free."""
from __future__ import annotations

import socket

# Ports tried from the one set.
TRIES = 20
# Seconds to wait for a listener on this machine: one answers at once, a free port only after seconds.
WAIT = 0.1


def served(port: int) -> bool:
    """Whether a program on this machine accepts connections on `port`."""
    with socket.socket() as probe:
        probe.settimeout(WAIT)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def free(port: int) -> int:
    """The first port from `port` up that no program serves; none of `TRIES`: an error."""
    for candidate in range(port, port + TRIES):
        if not served(candidate):
            return candidate
    raise RuntimeError(f"No port for the panel from {port} to {port + TRIES - 1}: all served")
