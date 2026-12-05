"""Writes a release version to the files release-it does not bump: `VERSION` in `src/midimap/version.py`, the heading
of `CHANGELOG.md` (`## <version> (unreleased)` becomes `## <version> (<date>)`, whatever version it named) and the
range `^<version>` of `@littlevoid/midimap` in the example app and the lock file (outside it, `npm ci` looks for the
package on npm). Run: `python tools/bump.py <version>`."""
from __future__ import annotations

import re
import sys
from collections.abc import Callable
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYTHON = REPO / "src" / "midimap" / "version.py"
CHANGELOG = REPO / "CHANGELOG.md"
EXAMPLE = REPO / "examples" / "web-vite" / "package.json"
LOCK = REPO / "package-lock.json"
ASSIGNED = re.compile(r'^VERSION = "[^"]*"$', re.MULTILINE)
UNRELEASED = re.compile(r"^## \S+ \(unreleased\)$", re.MULTILINE)
RANGE = re.compile(r'"@littlevoid/midimap": "\^[^"]*"')


def versioned(text: str, version: str) -> str:
    """`text` of `version.py` with `VERSION` set; an error when it has no such line."""
    changed, count = ASSIGNED.subn(f'VERSION = "{version}"', text)
    if count != 1:
        raise ValueError("version.py: no single VERSION line")
    return changed


def dated(text: str, version: str, day: date) -> str:
    """`text` of the changelog with its unreleased heading as `version` of `day`; an error without that heading."""
    changed, count = UNRELEASED.subn(f"## {version} ({day.isoformat()})", text, count=1)
    if count != 1:
        raise ValueError("CHANGELOG.md: no heading '## <version> (unreleased)'")
    return changed


def ranged(text: str, version: str) -> str:
    """`text` of a package or lock file with its one caret range of `@littlevoid/midimap` set to `version`."""
    changed, count = RANGE.subn(f'"@littlevoid/midimap": "^{version}"', text)
    if count != 1:
        raise ValueError("no single caret range of @littlevoid/midimap")
    return changed


def rewrite(path: Path, change: Callable[[str], str]) -> None:
    path.write_text(change(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage: python tools/bump.py <version>")
        return 1
    version = argv[0]
    rewrite(PYTHON, lambda text: versioned(text, version))
    rewrite(CHANGELOG, lambda text: dated(text, version, date.today()))
    for path in (EXAMPLE, LOCK):
        rewrite(path, lambda text: ranged(text, version))
    print(f"Version {version} in {PYTHON.relative_to(REPO)}, {CHANGELOG.name}, the example's range")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
