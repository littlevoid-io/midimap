"""The package of `midimap.tox` (`midimap/export`): imports renamed to the private name, the modules the DATs
need, the zip, and the importer that loads them from the zip bytes."""
from __future__ import annotations

import sys
import zipfile
from collections.abc import Iterator
from io import BytesIO
from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.export.bundle import (
    IMPORTER,
    PRIVATE,
    archive,
    closure,
    embedded,
    rename,
)
from midimap.export.importer import (
    ZipFinder,
    install,
    installed,
    uninstall,
)

ROOT = Path(__file__).parents[1] / "src" / "midimap"
# DATs of midimap: the extensions and two callbacks.
DATS = ("midimap.py", "chopexec_poll.py", "panel/panel.py", "panel/webserver_callbacks.py")


def sources() -> list[str]:
    return [(ROOT / name).read_text(encoding="utf-8") for name in DATS]


@pytest.fixture(scope="module")
def names() -> set[str]:
    return closure(sources(), ROOT)


@pytest.fixture
def bundled(names: set[str], tmp_path: Path) -> Iterator[Path]:
    install(archive(names, ROOT), PRIVATE, tmp_path)
    yield tmp_path
    uninstall(PRIVATE)


def test_rename_moves_midimap_imports_only() -> None:
    source = 'import midimap.td as td\nfrom midimap import getLogger\n    from midimap.x import (y,\n'
    text = 'NAME = "midimap"\nimport midimapping\nimport _midimap\n'
    assert rename(source + text) == (f"import {PRIVATE}.td as td\nfrom {PRIVATE} import getLogger\n"
                                     f"    from {PRIVATE}.x import (y,\n") + text


def test_embedded_imports_the_importer_before_the_first_private_import() -> None:
    source = '"""Doc."""\nfrom __future__ import annotations\n\nimport json\nfrom midimap.td import x\n'
    lines = embedded(source).splitlines()
    assert lines[3:6] == ["import json", f"import {IMPORTER}  # registers the importer of midimap.zip",
                          f"from {PRIVATE}.td import x"]
    assert embedded("import json\n") == "import json\n"


def test_closure_follows_imports_also_inside_functions(names: set[str]) -> None:
    assert {"midimap.midimap", "midimap.core.host", "midimap.base.td",
            "midimap.base.extension", "midimap.weblink.link", "midimap.devices.lcxl3.driver"} <= names
    assert all(name.startswith("midimap.") for name in names)
    assert not any(name.startswith("midimap.browser") for name in names)


def test_closure_refuses_names_of_package_inits() -> None:
    with pytest.raises(ValueError, match="package inits"):
        closure(["from midimap.base import ParamManager\n"], ROOT)


def test_archive_is_stable_and_holds_inits_and_resources(names: set[str]) -> None:
    data = archive(names, ROOT)
    assert data == archive(sorted(names), ROOT)
    entries = zipfile.ZipFile(BytesIO(data)).namelist()
    assert {f"{PRIVATE}/__init__.py", f"{PRIVATE}/core/__init__.py",
            f"{PRIVATE}/panel/error.html", f"{PRIVATE}/core/host.py"} <= set(entries)
    text = "".join(zipfile.ZipFile(BytesIO(data)).read(entry).decode() for entry in entries if entry.endswith(".py"))
    assert "from midimap" not in text and "import midimap" not in text


def test_modules_import_from_the_zip_under_the_private_name(bundled: Path) -> None:
    host = __import__(f"{PRIVATE}.core.host", fromlist=["Host"])
    access = __import__(f"{PRIVATE}.panel.access", fromlist=["failed"])
    finder = next(finder for finder in sys.meta_path if isinstance(finder, ZipFinder))
    assert host.__spec__ is not None and host.__spec__.loader is finder
    assert Path(str(host.__file__)).is_relative_to(bundled)
    assert access.failed(access.NOT_FOUND).status == 404
    assert finder.get_source(host.__name__).startswith('"""')
    assert finder.get_source(PRIVATE) == ""


def test_the_catalog_in_the_zip_finds_the_devices_with_their_tables_and_driver_modules(bundled: Path) -> None:
    catalog = __import__(f"{PRIVATE}.devices.catalog", fromlist=["DRIVERS"])
    assert list(catalog.DRIVERS) == ["lcxl3", "generic"]
    assert catalog.DRIVERS["lcxl3"].__name__ == f"{PRIVATE}.devices.lcxl3.driver"
    assert catalog.profile("lcxl3").is_file() and Path(catalog.FOLDER).is_relative_to(bundled)


def test_install_of_the_same_zip_keeps_the_modules_another_replaces_them(names: set[str], bundled: Path) -> None:
    data = archive(names, ROOT)
    module = __import__(f"{PRIVATE}.core.rows", fromlist=["Row"])
    install(data, PRIVATE, bundled)
    assert sys.modules[module.__name__] is module
    digest = installed(PRIVATE)
    install(archive(names - {"midimap.core.easing"}, ROOT), PRIVATE, bundled)
    assert installed(PRIVATE) not in (None, digest)
    assert module.__name__ not in sys.modules
    assert sum(getattr(finder, "name", None) == PRIVATE for finder in sys.meta_path) == 1
