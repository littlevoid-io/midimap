"""The git commit an export is made from (`Build` of the exported tox, `comp/devpars.py`)."""
from __future__ import annotations

import subprocess
from pathlib import Path

HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
# Marks a commit whose working tree holds changes: the export then differs from that commit.
DIRTY = "+dirty"


def revision(folder: Path) -> str:
    """The short commit of the repo that holds `folder`, with `DIRTY` when tracked files are changed."""
    commit = _git(folder, "rev-parse", "--short", "HEAD")
    changed = _git(folder, "status", "--porcelain", "--untracked-files=no")
    return commit + DIRTY if changed else commit


def _git(folder: Path, *arguments: str) -> str:
    try:
        done = subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True,
                              creationflags=HIDDEN)
    except (OSError, subprocess.CalledProcessError) as error:
        raise RuntimeError(f"git {arguments[0]} failed in {folder}: {error}") from error
    return done.stdout.strip()
