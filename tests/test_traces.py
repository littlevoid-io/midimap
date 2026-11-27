"""The event traces of `midimap/spec/traces` (recorded by `spec/record.py`) played again on the core host: each
input changes what the trace holds. Runs on CPython and, by `npm run test:python` of `web`, in Pyodide."""
from __future__ import annotations

import json
from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.spec.scenarios import SCENARIOS
from midimap.spec.trace import Player

from .helpers import MIDIMAP

TRACES = sorted((MIDIMAP / "spec" / "traces").glob("*.json"))


def test_every_scenario_has_a_trace() -> None:
    assert [path.stem for path in TRACES] == sorted(SCENARIOS)


@pytest.mark.parametrize("path", TRACES, ids=lambda path: path.stem)
def test_a_trace_plays_again_with_the_same_outputs(path: Path) -> None:
    trace = json.loads(path.read_text(encoding="utf-8"))
    player = Player(trace["setup"])
    assert player.observe() == trace["start"]
    for index, step in enumerate(trace["steps"]):
        assert player.play(step["in"]) == step["out"], f"step {index}: {step['in']}"
