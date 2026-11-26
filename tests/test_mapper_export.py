"""The package of `midimap.tox` (`midi/mapper/export`): imports renamed to the private name, the modules the DATs
need, the zip, and the importer that loads them from the zip bytes."""
from __future__ import annotations

import sys
import zipfile
from collections.abc import Iterator
from io import BytesIO
from pathlib import Path

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.export.bundle import (
    IMPORTER,
    PRIVATE,
    ROOT,
    archive,
    closure,
    embedded,
    rename,
)
from littlelib.midi.mapper.export.importer import (
    ZipFinder,
    install,
    installed,
    uninstall,
)

LIBRARY = Path(__file__).parents[1]
MAPPER = LIBRARY / "midi" / "mapper"
# DATs of the mapper: the extensions and two callbacks.
DATS = ("mapper.py", "chopexec_poll.py", "panel/panel.py", "panel/webserver_callbacks.py")


def sources() -> list[str]:
    return [(MAPPER / name).read_text(encoding="utf-8") for name in DATS]


@pytest.fixture(scope="module")
def names() -> set[str]:
    return closure(sources(), LIBRARY)


@pytest.fixture
def bundled(names: set[str], tmp_path: Path) -> Iterator[Path]:
    install(archive(names, LIBRARY), PRIVATE, tmp_path)
    yield tmp_path
    uninstall(PRIVATE)


def test_rename_moves_littlelib_imports_only() -> None:
    source = 'import littlelib.td as td\nfrom littlelib import getLogger\n    from littlelib.x import (y,\n'
    text = 'NAME = "littlelib"\nimport littlelibrary\n'
    assert rename(source + text) == (f"import {PRIVATE}.td as td\nfrom {PRIVATE} import getLogger\n"
                                     f"    from {PRIVATE}.x import (y,\n") + text


def test_embedded_imports_the_importer_before_the_first_private_import() -> None:
    source = '"""Doc."""\nfrom __future__ import annotations\n\nimport json\nfrom littlelib.td import x\n'
    lines = embedded(source).splitlines()
    assert lines[3:6] == ["import json", f"import {IMPORTER}  # registers the importer of midimap.zip",
                          f"from {PRIVATE}.td import x"]
    assert embedded("import json\n") == "import json\n"


def test_closure_follows_imports_also_inside_functions(names: set[str]) -> None:
    assert {"littlelib", "littlelib.td", "littlelib.midi.mapper.mapper", "littlelib.midi.mapper.core.host",
            "littlelib.utils.extensions.little_ext", "littlelib.utils.weblink.link"} <= names
    assert not any(name.startswith(("littlelib.config", "littlelib.env", "littlelib.midi.mapper.browser"))
                   for name in names)


def test_closure_refuses_names_of_package_inits() -> None:
    with pytest.raises(ValueError, match="package inits"):
        closure(["from littlelib.utils.params import ParamManager\n"], LIBRARY)


def test_archive_is_stable_and_holds_inits_and_resources(names: set[str]) -> None:
    data = archive(names, LIBRARY)
    assert data == archive(sorted(names), LIBRARY)
    entries = zipfile.ZipFile(BytesIO(data)).namelist()
    assert {f"{PRIVATE}/__init__.py", f"{PRIVATE}/midi/__init__.py", f"{PRIVATE}/midi/mapper/core/__init__.py",
            f"{PRIVATE}/midi/mapper/panel/error.html", f"{PRIVATE}/midi/mapper/core/host.py"} <= set(entries)
    text = "".join(zipfile.ZipFile(BytesIO(data)).read(entry).decode() for entry in entries if entry.endswith(".py"))
    assert "from littlelib" not in text and "import littlelib" not in text


def test_modules_import_from_the_zip_under_the_private_name(bundled: Path) -> None:
    host = __import__(f"{PRIVATE}.midi.mapper.core.host", fromlist=["Host"])
    access = __import__(f"{PRIVATE}.midi.mapper.panel.access", fromlist=["failed"])
    finder = next(finder for finder in sys.meta_path if isinstance(finder, ZipFinder))
    assert host.__spec__ is not None and host.__spec__.loader is finder
    assert Path(str(host.__file__)).is_relative_to(bundled)
    assert access.failed(access.NOT_FOUND).status == 404
    assert sys.modules[PRIVATE].getLogger("Test").name == "midimap.Test"
    assert finder.get_source(host.__name__).startswith('"""')
    assert finder.get_source(PRIVATE) == ROOT


def test_install_of_the_same_zip_keeps_the_modules_another_replaces_them(names: set[str], bundled: Path) -> None:
    data = archive(names, LIBRARY)
    module = __import__(f"{PRIVATE}.midi.mapper.core.rows", fromlist=["Row"])
    install(data, PRIVATE, bundled)
    assert sys.modules[module.__name__] is module
    digest = installed(PRIVATE)
    install(archive(names - {"littlelib.utils.easing.easing"}, LIBRARY), PRIVATE, bundled)
    assert installed(PRIVATE) not in (None, digest)
    assert module.__name__ not in sys.modules
    assert sum(getattr(finder, "name", None) == PRIVATE for finder in sys.meta_path) == 1
