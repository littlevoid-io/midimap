"""Fails when the archives of `uv build` in `dist/` hold a tox, or when the wheel lacks a run-time file the hosts read:
the device folders (`devices/<id>/`: tables, driver modules) and the panel pages (`td/panel/*.html`). Run after
`uv build`: `python tools/distcheck.py`."""
from __future__ import annotations

import runpy
import sys
import tarfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PACKAGE = REPO / "src" / "midimap"
DIST = REPO / "dist"
RUNTIME = ["devices/*/*.tsv", "devices/*/*.py", "td/panel/*.html"]


def required() -> list[str]:
    files = [path for pattern in RUNTIME for path in PACKAGE.glob(pattern)]
    return sorted(f"midimap/{path.relative_to(PACKAGE).as_posix()}" for path in files)


def toxes(names: list[str]) -> list[str]:
    return [name for name in names if name.endswith(".tox")]


def wheelProblems(wheel: Path) -> list[str]:
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
    missing = [f"{wheel.name}: {name} is missing" for name in required() if name not in names]
    return missing + [f"{wheel.name}: holds {name}" for name in toxes(names)]


def sdistProblems(sdist: Path) -> list[str]:
    with tarfile.open(sdist) as archive:
        names = archive.getnames()
    return [f"{sdist.name}: holds {name}" for name in toxes(names)]


def main() -> int:
    version = runpy.run_path(str(PACKAGE / "version.py"))["VERSION"]
    wheel = DIST / f"midimap-{version}-py3-none-any.whl"
    sdist = DIST / f"midimap-{version}.tar.gz"
    absent = [f"{path.relative_to(REPO)} is missing: run `uv build`" for path in (wheel, sdist) if not path.is_file()]
    problems = absent or wheelProblems(wheel) + sdistProblems(sdist)
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print(f"{wheel.name}, {sdist.name}: no tox; {len(required())} run-time files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
