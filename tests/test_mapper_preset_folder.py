"""The `Files` port on a folder (`comp/files.py`, `FolderFiles`): texts by preset name as files, written through a
temporary file, and a folder created by the first write."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.comp.files import FolderFiles, readText, writeText

if TYPE_CHECKING:
    from pathlib import Path

    from littlelib.midi.mapper.core.storage import Files


def test_a_text_is_written_through_a_temporary_file_only_when_it_changed(tmp_path: Path) -> None:
    path = tmp_path / "a.tsv"
    assert readText(path) is None
    assert (writeText(path, "x\n"), writeText(path, "x\n"), readText(path)) == (True, False, "x\n")
    assert [file.name for file in tmp_path.iterdir()] == ["a.tsv"]


def test_preset_files_are_texts_by_file_name_and_a_missing_one_reads_as_none(tmp_path: Path) -> None:
    """As `MemoryFiles` (`test_mapper_ports.py`), on disk."""
    folder = tmp_path / "presets"
    files: Files = FolderFiles(lambda: folder)
    assert files.names() == []
    files.write("intro", ("map", None))
    assert (files.read("intro"), files.names()) == (("map", None), ["intro.map.tsv"])
    files.write("intro", (None, "values"))
    files.move("intro", "outro")
    assert (files.read("intro"), files.read("outro")) == ((None, None), ("map", "values"))
    files.remove("outro")
    assert (files.names(), folder.is_dir()) == ([], True)


def test_the_folder_is_read_at_each_call(tmp_path: Path) -> None:
    """`Presetfolder` changed: the next call reads the other folder."""
    folders = [tmp_path / "a"]
    files = FolderFiles(lambda: folders[0])
    files.write("intro", ("map", "values"))
    folders[0] = tmp_path
    assert (files.names(), files.read("intro")) == (["a"], (None, None))
