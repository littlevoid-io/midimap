"""Prints the release tag `v<version>` of `src/midimap/version.py`. With a tag as argument, fails unless the tag is that
release tag. Run: `python tools/tag.py [tag]` (the release workflow passes the pushed tag)."""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

VERSION = Path(__file__).resolve().parents[1] / "src" / "midimap" / "version.py"


def main(argv: list[str]) -> int:
    tag = f"v{runpy.run_path(str(VERSION))['VERSION']}"
    if argv and argv[0] != tag:
        print(f"Tag {argv[0]} is not the version of src/midimap/version.py ({tag})", file=sys.stderr)
        return 1
    print(tag)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
