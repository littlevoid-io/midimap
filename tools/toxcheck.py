"""Fails when a tox holds project state: a panel key, an absolute path, a `Version` other than
`src/midimap/version.py` or a `Build` other than `source` ([saving](../docs/dev/release.md#tox-check)).

Local only: a tox is read with `toeexpand` of a TouchDesigner install, which CI has not. The tox container is not
readable with the standard library (no known header, no zlib, lzma or bz2 stream, uniform bytes).

Run: `python tools/toxcheck.py` (the tracked toxes as in the working tree), `--staged` (the git hooks: the staged
content of the toxes added or changed in the index), or with tox files as arguments."""
from __future__ import annotations

import argparse
import re
import runpy
import shlex
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

REPO = Path(__file__).resolve().parents[1]
VERSION_FILE = REPO / "src" / "midimap" / "version.py"
# Where TouchDesigner installs, the folder of its programs in an install and their suffix: macOS, else Windows.
MAC = sys.platform == "darwin"
INSTALLS = Path("/Applications") if MAC else Path("C:/Program Files/Derivative")
PROGRAMS = "TouchDesigner*.app/Contents/MacOS" if MAC else "TouchDesigner*/bin"
SUFFIX = "" if MAC else ".exe"
TOOL = f"{PROGRAMS}/toeexpand{SUFFIX}"
# The tox whose top COMP holds `Version` and `Build` (page `Dev`); read-only pars, so their lines are always written.
STAMPED = "midimap.tox"
BUILD = "source"
KEY = "Panelkey"
PACKED = ".vfs"
# A drive letter outside a word (`https://` is no path), or a home folder of macOS or Linux.
ABSOLUTE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]|/Users/|/home/")


def listed(toc: str) -> list[str]:
    """The files of an expansion, relative to its `.dir` folder: the lines of the `.toc` file without its header."""
    return [line for line in toc.splitlines() if line and not line.startswith("#")]


def parLines(text: str) -> dict[str, str]:
    """Par name to the rest of its line after the flags (`<name> <flags> <value> [<expression>]`), of a `.parm` file."""
    fields = (line.split(" ", 2) for line in text.splitlines())
    return {parts[0]: parts[2] for parts in fields if len(parts) == 3}


def keyProblems(files: dict[str, str]) -> list[str]:
    """A `Panelkey` line other than an empty constant (`""`) in any `.parm` file. The value is never reported."""
    parms = ((path, parLines(text)) for path, text in files.items() if path.endswith(".parm"))
    return [f"{path}: {KEY} is set" for path, pars in parms if KEY in pars and pars[KEY].strip() != '""']


def pathProblems(files: dict[str, str]) -> list[str]:
    """Each line of any file that holds an absolute path; for a `.parm` file with the name of its par. Not the
    packed files (`.vfs`): compressed bytes match by chance."""
    found = []
    for path, text in files.items():
        if path.endswith(PACKED):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if not ABSOLUTE.search(line):
                continue
            par = f" ({line.split(' ', 1)[0]})" if path.endswith(".parm") else ""
            found.append(f"{path} line {number}{par}: absolute path")
    return found


def stampProblems(parm: str, version: str) -> list[str]:
    """`Version` and `Build` of the top COMP's `.parm` text against the source's version and `BUILD`."""
    pars = parLines(parm)
    expected = {"Version": version, "Build": BUILD}
    missing = [f"{name} is missing" for name in expected if name not in pars]
    if missing:
        return missing
    values = {name: shlex.split(pars[name])[0] for name in expected}
    return [f"{name} is {values[name]}, expected {value}" for name, value in expected.items() if values[name] != value]


def problems(name: str, files: dict[str, str], version: str) -> list[str]:
    """Every problem of one expanded tox named `name`. Its top COMP's `.parm` file is the one outside a folder."""
    found = keyProblems(files) + pathProblems(files)
    if name == STAMPED:
        found += stampProblems(next((text for path, text in files.items() if path.count("/") == 0 and
                                     path.endswith(".parm")), ""), version)
    return found


def toeexpand() -> Path:
    """`toeexpand` of the TouchDesigner install changed last; exits when there is none."""
    tools = sorted(INSTALLS.glob(TOOL), key=lambda tool: tool.stat().st_mtime)
    if not tools:
        sys.exit(f"toeexpand not found ({INSTALLS / TOOL}): the tox check needs TouchDesigner and runs locally only")
    return tools[-1]


def expand(data: bytes, name: str, tool: Path, folder: Path) -> dict[str, str]:
    """The text files of the tox `data`, expanded in `folder` (an empty folder per tox), by path."""
    tox = folder / name
    tox.write_bytes(data)
    # `toeexpand` ends with 1 after a complete expansion: the `.toc` file tells success.
    result = subprocess.run([str(tool), name], cwd=folder, capture_output=True, text=True, check=False)
    toc = folder / f"{name}.toc"
    if not toc.is_file():
        raise RuntimeError(f"toeexpand failed on {name}: {result.stdout}{result.stderr}")
    expanded = folder / f"{name}.dir"
    return {path: (expanded / path).read_text(encoding="utf-8", errors="replace") for path in listed(toc.read_text())}


def git(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, check=True).stdout


def toxes(staged: bool, files: list[Path]) -> dict[str, bytes]:
    """Tox content by name: `files`, else the staged changed toxes (`staged`), else the tracked ones."""
    if files:
        return {str(path): path.read_bytes() for path in files}
    if staged:
        names = git("diff", "--cached", "--name-only", "-z", "--diff-filter=AM", "--", "*.tox").decode().split("\0")
        return {name: git("show", f":{name}") for name in names if name}
    names = git("ls-files", "-z", "--", "*.tox").decode().split("\0")
    return {name: (REPO / name).read_bytes() for name in names if name}


def report(found: dict[str, list[str]]) -> int:
    """Prints the problems by tox; 1 when there are any."""
    bad = {name: lines for name, lines in found.items() if lines}
    for name, lines in bad.items():
        print("\n".join(f"{name}: {line}" for line in lines))
    if bad:
        print("Project state in a tox: save it from a default state (docs/agents/saving-toxes.md).")
        return 1
    print(f"Toxes clean: {', '.join(found) or 'none to check'}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Fails when a tox holds project state (docs/agents/saving-toxes.md).")
    parser.add_argument("--staged", action="store_true", help="the staged content of the toxes changed in the index")
    parser.add_argument("files", nargs="*", type=Path, help="tox files to check instead of the tracked ones")
    args = parser.parse_args(argv)
    content = toxes(args.staged, args.files)
    if not content:
        return report({})
    version = runpy.run_path(str(VERSION_FILE))["VERSION"]
    tool = toeexpand()
    found = {}
    with TemporaryDirectory() as temporary:
        for index, (name, data) in enumerate(content.items()):
            folder = Path(temporary, str(index))
            folder.mkdir()
            found[name] = problems(Path(name).name, expand(data, Path(name).name, tool, folder), version)
    return report(found)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
