"""Pars of a saved tox put back to their defaults, in the file: the staged copy (`build.py`) never holds them, as a
copy with `Panelactive` on or a `Mapfile` would open a server and the map file of this project. `toeexpand` writes a
tox as text files, one line per par that is not at its default; `toecollapse` packs them again."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

# Windows: no console window for the tools.
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def unset(tox: Path, names: tuple[str, ...], tools: Path) -> Path:
    """Removes the values of the pars `names` of the top COMP of `tox`: they load at their defaults. `tools`: the
    folder of `toeexpand` and `toecollapse` (`app.binFolder`)."""
    with TemporaryDirectory() as folder:
        work = Path(shutil.copy(tox, folder))
        run(tools / "toeexpand", work, folder)
        pars = Path(f"{work}.dir") / f"{tox.stem}.parm"
        lines = pars.read_text(encoding="utf-8").splitlines(keepends=True)
        kept = [line for line in lines if line.split(" ", 1)[0] not in names]
        if len(lines) - len(kept) != len(names):
            raise RuntimeError(f"{tox.name} does not hold each of {names} once")
        pars.write_text("".join(kept), encoding="utf-8", newline="")
        work.unlink()
        run(tools / "toecollapse", Path(f"{work}.toc"), folder)
        shutil.copy(work, tox)
    return tox


def run(tool: Path, file: Path, folder: str) -> None:
    """Runs a tox tool on `file` in `folder`. No check of the exit code: `toeexpand` ends with 1 after a complete
    expansion; a tool that failed leaves no file for the next step."""
    subprocess.run([str(tool), str(file)], cwd=folder, check=False, capture_output=True, creationflags=HIDDEN)
