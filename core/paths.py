"""File paths of the `midimap` COMP: a file inside the project folder is stored relative to it."""
from __future__ import annotations

import os
from pathlib import PurePath


def collapsed(path: str, folder: str) -> str:
    """`path` relative to `folder`, with forward slashes, when it is absolute and inside `folder`; else `path`."""
    if not os.path.isabs(path):
        return path
    full, root = PurePath(os.path.normpath(path)), PurePath(os.path.normpath(folder))
    return full.relative_to(root).as_posix() if full.is_relative_to(root) else path
