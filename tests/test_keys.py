from littlelib.midi.mapper.panel.keys import chord


def test_chord_holds_ctrl_and_the_key() -> None:
    script = chord("c", False)
    assert "key:\"c\"" in script
    assert "ctrlKey:true,shiftKey:false" in script


def test_chord_quotes_the_key() -> None:
    assert "key:\"\\\"\"" in chord('"', True)
