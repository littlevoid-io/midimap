"""The package of `midimap.tox` (`midimap/td/export`): the wheel's TouchDesigner files, imports renamed to the private
name, the zip, and the importer that loads them from the zip bytes."""
from __future__ import annotations

import subprocess
import sys
import zipfile
from collections.abc import Iterator
from io import BytesIO
from pathlib import Path

import pytest  # type: ignore[import-not-found]

from midimap.devices.catalog import DRIVERS
from midimap.devices.loader import renamed
from midimap.td.export.bundle import (
    IMPORTER,
    PRIVATE,
    archive,
    embedded,
    packed,
    touchdesigner,
    tree,
)
from midimap.td.export.importer import (
    ZipFinder,
    install,
    installed,
    uninstall,
)
from midimap.td.panel import access, loading

REPO = Path(__file__).parents[1]
ROOT = REPO / "src" / "midimap"
# The files of the synced DATs of midimap that are no modules: the built page (`panel/text_page`).
PAGE = "midimap/td/panel/panel.html"


@pytest.fixture(scope="module")
def paths() -> list[str]:
    return packed([PAGE], ROOT)


@pytest.fixture
def bundled(paths: list[str], tmp_path: Path) -> Iterator[Path]:
    install(archive(paths, ROOT), PRIVATE, tmp_path)
    yield tmp_path
    uninstall(PRIVATE)


def test_rename_moves_midimap_imports_only() -> None:
    source = 'import midimap.td as td\nfrom midimap import getLogger\n    from midimap.x import (y,\n'
    text = 'NAME = "midimap"\nimport midimapping\nimport _midimap\n'
    assert renamed(source + text, PRIVATE) == (f"import {PRIVATE}.td as td\nfrom {PRIVATE} import getLogger\n"
                                     f"    from {PRIVATE}.x import (y,\n") + text


def test_embedded_imports_the_importer_before_the_first_private_import() -> None:
    source = '"""Doc."""\nfrom __future__ import annotations\n\nimport json\nfrom midimap.td import x\n'
    lines = embedded(source).splitlines()
    assert lines[3:6] == ["import json", f"import {IMPORTER}  # registers the importer of midimap.zip",
                          f"from {PRIVATE}.td import x"]
    assert embedded("import json\n") == "import json\n"


def test_the_rule_keeps_the_files_of_the_touchdesigner_host_from_the_entries_of_a_wheel() -> None:
    kept = ["midimap/__init__.py", "midimap/core/host.py", "midimap/devices/lcxl3/profile.tsv",
            "midimap/td/midimap.py", "midimap/td/panel/error.html", PAGE, "midimap/version.py"]
    dropped = ["midimap/browser/bridge.py", "midimap/devices/lcxl3/notes.md", "midimap/td/base/td.pyi",
               "midimap/td/weblink/README.md", "midimap-0.1.0.dist-info/METADATA"]
    assert touchdesigner([*dropped, *reversed(kept)]) == sorted(kept)


def test_the_files_of_the_tree_are_the_files_of_the_wheel(tmp_path: Path) -> None:
    subprocess.run(["uv", "build", "--wheel", "--quiet", "--out-dir", str(tmp_path), str(REPO)], check=True)
    (wheel,) = tmp_path.glob("*.whl")
    with zipfile.ZipFile(wheel) as built:
        assert touchdesigner(built.namelist()) == touchdesigner(tree(ROOT))


def test_the_zip_holds_every_file_of_the_rule_but_the_pages_of_the_dats(paths: list[str]) -> None:
    assert sorted({*paths, PAGE}) == touchdesigner(tree(ROOT))
    assert PAGE not in paths
    assert "midimap/td/midimap.py" in packed(["midimap/td/midimap.py"], ROOT)
    with pytest.raises(ValueError, match="not in the wheel: midimap/td/midimap.tox"):
        packed(["midimap/td/midimap.tox"], ROOT)


def test_archive_is_stable_and_holds_inits_and_resources(paths: list[str]) -> None:
    data = archive(paths, ROOT)
    assert data == archive(sorted(paths, reverse=True), ROOT)
    entries = zipfile.ZipFile(BytesIO(data)).namelist()
    assert {f"{PRIVATE}/__init__.py", f"{PRIVATE}/core/__init__.py", f"{PRIVATE}/td/panel/__init__.py",
            f"{PRIVATE}/td/panel/error.html", f"{PRIVATE}/core/host.py"} <= set(entries)
    assert not any(entry.startswith(f"{PRIVATE}/browser/") for entry in entries)
    text = "".join(zipfile.ZipFile(BytesIO(data)).read(entry).decode() for entry in entries if entry.endswith(".py"))
    assert "from midimap" not in text and "import midimap" not in text


def test_modules_import_from_the_zip_under_the_private_name(bundled: Path) -> None:
    host = __import__(f"{PRIVATE}.core.host", fromlist=["Host"])
    bundledAccess = __import__(f"{PRIVATE}.td.panel.access", fromlist=["failed"])
    finder = next(finder for finder in sys.meta_path if isinstance(finder, ZipFinder))
    assert host.__spec__ is not None and host.__spec__.loader is finder
    assert Path(str(host.__file__)).is_relative_to(bundled)
    assert bundledAccess.failed(bundledAccess.NOT_FOUND).status == 404
    assert finder.get_source(host.__name__).startswith('"""')
    assert finder.get_source(PRIVATE) == ""


def test_the_pages_of_access_and_loading_are_found_from_files_and_from_the_zip(bundled: Path) -> None:
    pages = {"access": (ROOT / "td/panel/error.html"), "loading": (ROOT / "td/panel/loading.html")}
    for name, module in (("access", access), ("loading", loading)):
        zipped = __import__(f"{PRIVATE}.td.panel.{name}", fromlist=["TEMPLATE"])
        assert module.TEMPLATE.template == zipped.TEMPLATE.template == pages[name].read_text(encoding="utf-8")
        assert Path(str(zipped.__file__)).is_relative_to(bundled)


def test_the_catalog_in_the_zip_finds_the_devices_with_their_tables_and_driver_modules(bundled: Path) -> None:
    catalog = __import__(f"{PRIVATE}.devices.catalog", fromlist=["DRIVERS"])
    assert list(catalog.DRIVERS) == list(DRIVERS) and "lcxl3" in DRIVERS
    assert type(catalog.DRIVERS["lcxl3"]).__module__ == f"{PRIVATE}.devices.lcxl3.driver"
    assert catalog.profile("lcxl3").is_file() and Path(catalog.FOLDER).is_relative_to(bundled)


def test_a_project_driver_from_the_zip_subclasses_the_driver_of_the_zip(bundled: Path, tmp_path: Path) -> None:
    folder = tmp_path / "devices" / "desk"
    folder.mkdir(parents=True)
    files = {"profile.tsv": "control\tkind\trow\tcol\tsource\tindex\nk1\tbutton\t1\t1\tch1n1\t1\n",
             "driver.tsv": "setting\tvalue\nname\tDesk\n",
             "driver.py": "from midimap.drivers.driver import Driver\n\n\nclass Desk(Driver):\n    IDENTIFY = True\n"}
    for name, text in files.items():
        (folder / name).write_text(text, encoding="utf-8")
    catalog = __import__(f"{PRIVATE}.devices.catalog", fromlist=["merged"])
    zipped = __import__(f"{PRIVATE}.drivers.driver", fromlist=["Driver"])
    found, desk = catalog.merged(folder.parent), catalog.load(folder)
    assert found.errors == {} and isinstance(found.drivers["desk"], zipped.Driver) and desk.IDENTIFY
    assert type(desk).__module__ == f"{PRIVATE}.devices.loaded.desk"


def test_install_of_the_same_zip_keeps_the_modules_another_replaces_them(paths: list[str], bundled: Path) -> None:
    data = archive(paths, ROOT)
    module = __import__(f"{PRIVATE}.core.rows", fromlist=["Row"])
    install(data, PRIVATE, bundled)
    assert sys.modules[module.__name__] is module
    digest = installed(PRIVATE)
    install(archive([path for path in paths if path != "midimap/core/easing.py"], ROOT), PRIVATE, bundled)
    assert installed(PRIVATE) not in (None, digest)
    assert module.__name__ not in sys.modules
    assert sum(getattr(finder, "name", None) == PRIVATE for finder in sys.meta_path) == 1
