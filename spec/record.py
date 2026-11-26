"""Records the event traces: plays each scenario of `scenarios.py` on the Python host (`trace.py`) and writes
`traces/<scenario>.json`, one step per line; traces of scenarios that are gone are removed. The same scenarios give
the same bytes. Run: `uv run --no-project python modules/littlelib/midi/mapper/spec/record.py`."""
from __future__ import annotations

import json
import sys
import types
from pathlib import Path
from typing import Any

TRACES = Path(__file__).resolve().parent / "traces"
LITTLELIB = Path(__file__).resolve().parents[3]


def standalone() -> None:
    """Makes `littlelib` importable without its package init, which needs TouchDesigner (as `tests/conftest.py`)."""
    sys.path.insert(0, str(LITTLELIB.parent))
    for name, path in (("littlelib", LITTLELIB), ("littlelib.utils", LITTLELIB / "utils")):
        package = types.ModuleType(name)
        package.__path__ = [str(path)]
        sys.modules.setdefault(name, package)


def text(name: str, scenario: dict[str, Any], start: Any, outputs: list[Any]) -> str:
    """The trace file: the scenario, what the first bind sent (`start`), and each input with what it changed."""
    steps = [{"in": step, "out": out} for step, out in zip(scenario["steps"], outputs, strict=True)]
    head = {"scenario": name, "about": scenario["about"], "setup": scenario["setup"], "start": start}
    lines = [f"  {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}," for key, value in head.items()]
    body = ",\n".join(f"    {json.dumps(step, ensure_ascii=False)}" for step in steps)
    return "{\n" + "\n".join(lines) + '\n  "steps": [\n' + body + "\n  ]\n}\n"


def main() -> None:
    standalone()
    from littlelib.midi.mapper.spec.observer import plain
    from littlelib.midi.mapper.spec.scenarios import SCENARIOS
    from littlelib.midi.mapper.spec.trace import Player

    TRACES.mkdir(exist_ok=True)
    for old in TRACES.glob("*.json"):
        old.unlink()
    for name, scenario in SCENARIOS.items():
        player = Player(plain(scenario["setup"]))
        start = player.observe()
        outputs = [player.play(step) for step in plain(scenario["steps"])]
        (TRACES / f"{name}.json").write_bytes(text(name, scenario, start, outputs).encode("utf-8"))


if __name__ == "__main__":
    main()
