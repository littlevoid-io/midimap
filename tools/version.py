"""Fails when the version of the npm package (`web/package.json`) is not the version of the Python package
(`src/midimap/version.py`). Run: `python tools/version.py`."""
from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PYTHON = REPO / "src" / "midimap" / "version.py"
NPM = REPO / "web" / "package.json"


def main() -> int:
    python = runpy.run_path(str(PYTHON))["VERSION"]
    npm = json.loads(NPM.read_text(encoding="utf-8"))["version"]
    if python != npm:
        print(f"Versions differ: {PYTHON.relative_to(REPO)} {python}, {NPM.relative_to(REPO)} {npm}")
        return 1
    print(f"Version {python}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
