"""Writes a release version to the files release-it does not bump: `VERSION` in `src/midimap/version.py` and the
heading of `CHANGELOG.md` (`## <version> (unreleased)` becomes `## <version> (<date>)`, whatever version it named).
Run: `python tools/bump.py <version>`."""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYTHON = REPO / "src" / "midimap" / "version.py"
CHANGELOG = REPO / "CHANGELOG.md"
ASSIGNED = re.compile(r'^VERSION = "[^"]*"$', re.MULTILINE)
UNRELEASED = re.compile(r"^## \S+ \(unreleased\)$", re.MULTILINE)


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


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("Usage: python tools/bump.py <version>")
        return 1
    version = argv[0]
    PYTHON.write_text(versioned(PYTHON.read_text(encoding="utf-8"), version), encoding="utf-8", newline="\n")
    changelog = dated(CHANGELOG.read_text(encoding="utf-8"), version, date.today())
    CHANGELOG.write_text(changelog, encoding="utf-8", newline="\n")
    print(f"Version {version} in {PYTHON.relative_to(REPO)} and {CHANGELOG.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
