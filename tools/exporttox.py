"""Exports `src/midimap/dist/midimap.tox` without an open project: starts TouchDesigner on `dev/release.toe`, whose
`release.py` loads `midimap.tox`, exports it and quits; then checks the export as `toxcheck.py` does, with `Build`
the commit. Run from a clean tree at the release commit: `python tools/exporttox.py`. `TOUCHDESIGNER`: the
executable to use; else the install changed last."""
from __future__ import annotations

import os
import runpy
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import toxcheck

REPO = toxcheck.REPO
TOE = REPO / "dev" / "release.toe"
SOURCE = REPO / "src"
EXPORT = SOURCE / "midimap" / "dist" / "midimap.tox"
EXECUTABLE = f"{toxcheck.PROGRAMS}/TouchDesigner{toxcheck.SUFFIX}"
# Seconds TouchDesigner gets to start, export and quit: about 10, nearly all of it the start.
TIMEOUT = 180


def touchdesigner() -> Path:
    """`TOUCHDESIGNER`, else the executable of the install changed last; exits when there is none."""
    if os.environ.get("TOUCHDESIGNER"):
        return Path(os.environ["TOUCHDESIGNER"])
    found = sorted(toxcheck.INSTALLS.glob(EXECUTABLE), key=lambda path: path.stat().st_mtime)
    if not found:
        sys.exit(f"TouchDesigner not found ({toxcheck.INSTALLS / EXECUTABLE}): set TOUCHDESIGNER to its executable")
    return found[-1]


def exported(executable: Path, result: Path) -> str:
    """Runs the export in TouchDesigner; what `release.py` wrote to `result`: `ok` and the path, or the error."""
    settings = {"MIDIMAP_RELEASE": "1", "MIDIMAP_SOURCE": str(SOURCE), "MIDIMAP_RESULT": str(result)}
    subprocess.run([str(executable), str(TOE)], env={**os.environ, **settings}, timeout=TIMEOUT, check=False)
    if not result.is_file():
        return "error\nTouchDesigner ended without a result: open dev/release.toe by hand and read the textport"
    return result.read_text(encoding="utf-8")


def unexpected(problems: list[str], commit: str) -> list[str]:
    """The `problems` of the export other than its build stamp, which must be `commit` without `+dirty`."""
    stamp = f"Build is {commit}, expected {toxcheck.BUILD}"
    missing = [] if stamp in problems else [f"no '{stamp}'"]
    return [*(problem for problem in problems if problem != stamp), *missing]


def problems(folder: Path) -> list[str]:
    files = toxcheck.expand(EXPORT.read_bytes(), EXPORT.name, toxcheck.toeexpand(), folder)
    version = runpy.run_path(str(toxcheck.VERSION_FILE))["VERSION"]
    commit = toxcheck.git("rev-parse", "--short", "HEAD").decode().strip()
    return unexpected(toxcheck.problems(EXPORT.name, files, version), commit)


def main() -> int:
    with TemporaryDirectory() as temporary:
        outcome = exported(touchdesigner(), Path(temporary, "result.txt"))
        if not outcome.startswith("ok"):
            print(outcome)
            return 1
        found = problems(Path(temporary))
    if found:
        print("\n".join(f"{EXPORT.relative_to(REPO)}: {problem}" for problem in found))
        return 1
    print(f"Exported {EXPORT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
