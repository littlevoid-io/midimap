"""Easing curves (`core/easing.py`)."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core.easing import EASINGS


@pytest.mark.parametrize("name", list(EASINGS))
def test_curves_keep_the_ends(name: str) -> None:
    assert EASINGS[name](0) == pytest.approx(0, abs=1e-9)
    assert EASINGS[name](1) == pytest.approx(1, abs=1e-9)


def test_names_follow_family_and_kind() -> None:
    assert EASINGS["Linear.None"](0.25) == 0.25
    assert EASINGS["Quadratic.In"](0.5) == 0.25
    assert EASINGS["Quadratic.Out"](0.5) == 0.75
    assert len(EASINGS) == 41


@pytest.mark.parametrize("family", ["Quadratic", "Cubic", "Sinusoidal", "Exponential", "Circular", "Bounce"])
def test_out_in_is_fast_at_the_ends_and_slow_in_the_middle(family: str) -> None:
    curve = EASINGS[f"{family}.OutIn"]
    assert curve(0.5) == pytest.approx(0.5)
    assert curve(0.25) > 0.25
    assert curve(0.75) < 0.75
    assert curve(0.25) == pytest.approx(1 - curve(0.75))
