"""The probe log tool of a new device (`docs/agents/new-device.md`): `tools/probelog.py` with `tools/probekinds.py`: the
kind and encoding guessed from logged values, a log summarised per label, bad logs refused."""
from __future__ import annotations

import pytest  # type: ignore[import-not-found]

from tools.probekinds import guess, spread
from tools.probelog import Entry, parseLog, received, summarise


@pytest.mark.parametrize("kind, values, expected", [
    ("CC", [0, 127, 0], "button (on 127)"),
    ("CC", [0, 1, 64, 127], "absolute 0..127"),
    ("CC", [65, 65, 63], "relative encoder: offset"),
    ("CC", [65, 66], "relative encoder: offset or signed"),
    ("CC", [1, 2, 127, 126], "relative encoder: twos"),
    ("CC", [1, 66], "relative encoder: signed"),
    ("note", [100, 0], "button (note, on velocity [100])"),
    ("pitch bend", [8192], "fader (pitch, 8192..8192 of 0..16383)"),
])
def test_guess_reads_kind_and_encoding_from_values(kind: str, values: list[int], expected: str) -> None:
    assert guess(kind, values) == expected
    assert spread([65, 65, 62]) == "62x1 65x2" and spread(list(range(10))) == "0..9, 10 distinct"


def test_a_log_is_summarised_per_label_with_sends_and_answers() -> None:
    log = ("port\tgesture\tseconds\tbytes\n1\tb01\t0.1\tBF 0D 00\n1\tb01\t0.2\tBF 0D 7F\n1\tb01\t0.3\tB0 01 41\n"
           "1\tb01\t0.3\tB0 21 10\n1\tb01\t0.4\t99 24 64\n1\tb01\t0.5\tE0 00 40\nout1\to01\t1.0\tF0 7E 7F 06 01 F7\n"
           "1\to01\t1.1\tF0 7E 00 06 02 F7\nhuman\to01\t5.0\t1 yes\nhuman\to01\t6.0\t1 yes\n")
    entries = parseLog(log)
    assert entries[-1] == Entry("human", "o01", 6.0, (), "1 yes")
    assert [entry.port for entry in received(entries)] == ["1"] * 7
    assert summarise(entries).split("\n") == [
        "# b01",
        "port 1 CC 13 ch 16  x2  first 0 127  values 0x1 127x1  button (on 127)",
        "port 1 CC 1 ch 1  x1  first 65  values 65x1  relative encoder: offset or signed",
        "port 1 CC 33 ch 1  x1  first 16  values 16x1  absolute 16..16",
        "port 1 note 36 ch 10  x1  first 100  values 100x1  button (note, on velocity [100])",
        "port 1 pitch bend ch 1  x1  first 8192  values 8192x1  fader (pitch, 8192..8192 of 0..16383)",
        "14-bit pair? port 1 CC 1 ch 1 with CC 33", "",
        "# o01", "sent out1 F0 7E 7F 06 01 F7  x1", "port 1 sysex F0 7E 00 06 02 F7  x1",
        "human: 1 yes", "human: 1 yes",
    ]
    assert summarise(entries, ("o01",)).startswith("# o01")


@pytest.mark.parametrize("text, message", [
    ("port\tgesture\n", "header"),
    ("port\tgesture\tseconds\tbytes\n1\tknob\t0.1\n", "line 2: 3 cells"),
])
def test_bad_logs_raise(text: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        parseLog(text)