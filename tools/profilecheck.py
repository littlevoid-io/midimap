"""Checks a device profile and, optionally, its driver table: parses both as the hosts do, prints every control with
its MIDI message and encoding, and lists errors (parse errors, grid cells or feedback addresses taken twice) and
warnings (numbers missing in a run, unknown icons, controls without an index). Method: `docs/agents/new-device.md`.

Run from the repo root: `uv run python -m tools.profilecheck <profile.tsv> [--driver <driver.tsv>] [--log <probe.tsv>]`;
the profile may be in any folder (a project device). Exit code 1 on an error."""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

from midimap.core.presets import textCells
from midimap.core.profile import Control, parseProfile
from midimap.devices.loader import MODULE, run, subclass
from midimap.drivers.settings import Settings, parseSettings
from tools.probelog import parseLog, received
from tools.profilefindings import (
    ICONS_FILE,
    collisions,
    coverage,
    describe,
    gaps,
    iconNames,
    overlaps,
    unfed,
    unknownIcons,
    unslotted,
)

COLUMNS = ("control", "kind", "message", "index", "cell", "span", "encoding")


def rows(controls: list[Control]) -> list[tuple[str, ...]]:
    """One line per control: name, kind, message, index, grid cell, span, encoding (`-`: the driver's)."""
    return [(control.name, control.kind, describe(control.source), "-" if control.index is None else str(control.index),
             f"{control.row},{control.column}", f"{control.width}x{control.height}", control.encoding or "-")
            for control in controls]


def aligned(lines: list[tuple[str, ...]]) -> str:
    widths = [max(len(line[column]) for line in lines) for column in range(len(lines[0]))]
    return "\n".join("  ".join(cell.ljust(width) for cell, width in zip(line, widths, strict=True)).rstrip()
                     for line in lines)


def summary(controls: list[Control]) -> str:
    kinds = Counter(control.kind for control in controls)
    return ", ".join(f"{count} {kind}" for kind, count in kinds.items())


def settingsText(settings: Settings) -> str:
    messages = {"start": settings.start, "stop": settings.stop}
    lines = [f"name {settings.name}", f"encoder {settings.encoder}", f"feedback {settings.feedback}"]
    lines += [f"{name} {' '.join(f'{byte:02X}' for byte in message)}" for name, sent in messages.items() for message in sent]
    ready = "ready at start" if settings.ready is None else " ".join(f"{byte:02X}" for byte in settings.ready)
    return "\n".join([*lines, f"ready {ready}"])


def findings(controls: list[Control], settings: Settings | None,
             lit: tuple[str, ...] = ()) -> tuple[list[str], list[str]]:
    """Errors and warnings of a parsed profile and its driver settings (None: a Python driver, no driver table).
    `lit`: the kinds a Python driver lights, left out of the warning about controls without feedback."""
    feedback = "none" if settings is None else settings.feedback
    shared = collisions(controls)
    unlit = [control for control in controls if control.kind not in lit]
    errors = overlaps(controls) + (shared if feedback == "value" else [])
    warnings = (gaps(controls) + unknownIcons(controls, iconNames(ICONS_FILE.read_text(encoding="utf-8")))
                + unslotted(controls) + ([] if settings is None else unfed(unlit, feedback))
                + ([] if feedback == "value" else shared))
    return errors, warnings


def lights(profile: Path) -> tuple[str, ...]:
    """The kinds the Python driver of the device folder of `profile` lights (its `FLOORS`, run from its file as for a
    project device, `devices/loader.py`); none without a `driver.py`. Any folder, in the repo or not."""
    script = profile.parent / f"{MODULE}.py"
    return tuple(subclass(run(script, profile.parent.name)).FLOORS) if script.is_file() else ()


def report(profile: Path, driver: Path | None, log: Path | None = None) -> tuple[str, int]:
    """The printed report and the exit code. `log`: a probe log (`tools/probelog.py`) to compare the sources with."""
    try:
        controls = parseProfile(textCells(profile.read_text(encoding="utf-8")))
        settings = None if driver is None else parseSettings(textCells(driver.read_text(encoding="utf-8")))
        entries = [] if log is None else parseLog(log.read_text(encoding="utf-8"))
        lit = lights(profile)
    except ValueError as error:
        return f"Error: {error}", 1
    errors, warnings = findings(controls, settings, lit)
    warnings += [] if log is None else coverage(controls, [entry.message for entry in received(entries)])
    parts = [f"Profile {profile}: {len(controls)} lines ({summary(controls)})", aligned([COLUMNS, *rows(controls)])]
    parts += [] if settings is None else [f"Driver table {driver}:\n{settingsText(settings)}"]
    parts += [f"Errors ({len(errors)}):", *errors, f"Warnings ({len(warnings)}):", *warnings]
    return "\n".join(parts), int(bool(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a device profile and its driver table.")
    parser.add_argument("profile", type=Path)
    parser.add_argument("--driver", type=Path, default=None)
    parser.add_argument("--log", type=Path, default=None, help="probe log: sources missing on either side")
    arguments = parser.parse_args()
    text, code = report(arguments.profile, arguments.driver, arguments.log)
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
