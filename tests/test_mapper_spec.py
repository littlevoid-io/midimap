"""The tables of `midi/mapper/spec` (actions, styles, curve names, palette), shared with the web page: `core/spec.py`
and the curve names of `curves.json` are generated (`spec/generate.py`), the names from `utils/easing`."""
from __future__ import annotations

from pathlib import Path

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.spec import CURVES
from littlelib.midi.mapper.spec.generate import outputs

GENERATED = outputs()


@pytest.mark.parametrize("path", list(GENERATED), ids=lambda path: path.name)
def test_the_generated_files_are_current(path: Path) -> None:
    assert path.read_text(encoding="utf-8") == GENERATED[path]


def test_24_curves_have_no_dialkit_name() -> None:
    assert sum(name is None for name in CURVES.values()) == 24
