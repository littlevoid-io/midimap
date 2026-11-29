"""Export of `midimap.tox` (`docs/dev/touchdesigner-host.md#export`): a copy of the midimap COMP without
files. Run in TouchDesigner: pulse `Exporttox` (`MidimapExt.Export`).

The copy is inert: its pars are made neutral (no ports, `Active` and `Panelactive` off, no key) before any of its
operators exists, and the tables it opens ports or files from are emptied before the operators that read them are
copied. The source COMP is only read. `DEFAULTS` come back in the saved file only (`defaults.py`)."""
from __future__ import annotations

from pathlib import Path

import midimap.td.base.td as td
import midimap.td.export.importer as importer
from midimap.td.base.params import requirePar, setIfChanged
from midimap.td.comp.devpars import dropTools, stampBuild
from midimap.td.comp.ports import Ports
from midimap.td.export.bundle import IMPORTER, PRIVATE, ZIP, archive, embedded, packed
from midimap.td.export.defaults import unset
from midimap.td.export.library import clear, expressions
from midimap.td.export.revision import revision

ROOT = Path(__file__).resolve().parents[2]
# The temporary COMP beside the source that holds the copy; `Root` of the copy points at it, so nothing binds.
STAGE = "midimap_export"
NAME = "midimap"
# Pars of the copy before its operators exist: no MIDI port, no server, no key, no files of this project. Empty ports
# are found by name, and `Active` off would release the device found: the generic driver finds none.
NEUTRAL = {"Active": False, "Panelactive": False, "Driver": "generic", "Inport": "", "Outport": "", "Panelkey": "",
           "Mapfile": "", "Profile": "", "Followselection": False, "Pollalways": False, "Preset": ""}
# Pars the saved tox holds at their defaults: on, the automatic driver, the panel on, the map file of the project that
# loads it, no key (the first start makes one, `ensureKey`), the profile of the device in use. Each must differ from
# its default in the copy (`unset`).
DEFAULTS = ("Active", "Driver", "Panelactive", "Mapfile", "Panelkey", "Profile")
# Tables copied and emptied before the operators that read them: ports, map rows, state of this project.
TABLES = ("table_device", "table_map", "table_state", "table_bindings")
# Set last: the extension starts with the copy complete and neutral.
EXTENSION_PARS = ("ext0object", "ext0name", "ext0promote")


def export(source: COMP, path: Path) -> Path:
    """Writes `midimap.tox` from `source` to `path`; the copy is destroyed afterwards."""
    copy = stage(source)
    try:
        return unset(save(copy, path), DEFAULTS, Path(td.app.binFolder))
    finally:
        discard(copy)


def stage(source: COMP) -> COMP:
    """The inert copy of `source` with the package in its VFS and every file embedded, in `STAGE` beside it."""
    parent = source.parent().asType(td.COMP)
    if parent.op(STAGE) is not None:
        raise RuntimeError(f"{STAGE} exists beside {source.name}: destroy it first")
    holder = parent.create(td.baseCOMP, STAGE).asType(td.COMP)
    # The file expressions of the copy (`parent().fileFolder`, `me.fileFolder`) then name the files of the source while
    # staged; nothing is loaded from or saved to this path.
    requirePar(holder, "externaltox").val = f"{source.fileFolder}/{STAGE}.tox"
    copy = holder.create(td.baseCOMP, NAME).asType(td.COMP)
    neutralize(copy, source)
    duplicate(copy, source)
    dats = [par.owner.asType(td.DAT) for par in expressions(copy) if par.name == "file"]
    package(copy, [wheelPath(dat) for dat in dats])
    for dat in dats:
        detach(dat)
    for par in expressions(copy):
        clear(par)
    for name in EXTENSION_PARS:
        requirePar(copy, name).val = requirePar(source, name).val
    return copy


def neutralize(copy: COMP, source: COMP) -> None:
    """The custom pars of `source` on `copy`, at their defaults, unbound, then `NEUTRAL`; the parent shortcut, so
    `parent.Midimap` of the copied operators names the copy from their first cook (`webserver`, `webrender`), and the
    operator viewer (the panel). Page `Dev` keeps `Version` and `Build` (`devpars.py`). `copy` has no operators yet."""
    for name in ("parentshortcut", "opviewer"):
        requirePar(copy, name).val = requirePar(source, name).val
    copy.viewer = True
    copy.copyParameters(source, custom=True, builtin=False)
    copy.resetPars(includeBuiltin=False)
    dropTools(copy)
    stampBuild(copy, revision(ROOT))
    for name, value in NEUTRAL.items():
        par = requirePar(copy, name)
        setIfChanged(par, "mode", td.ParMode.CONSTANT)
        setIfChanged(par, "val", value)
        if par.eval() != value:
            raise RuntimeError(f"{name} of the copy is not neutral")


def duplicate(copy: COMP, source: COMP) -> None:
    """The operators of `source` in `copy`: `TABLES` first, emptied, then the rest. Watched owners are dropped; the
    project save hook is off while staged (it writes preset files)."""
    for name in TABLES:
        table = copy.copy(source.opex(name)).asType(td.tableDAT)
        if requirePar(table, "file").eval():
            raise RuntimeError(f"{name} of the copy is synced to a file")
        table.clear()
    Ports(copy).close()
    copy.copyOPs([child for child in source.findChildren(depth=1, includeUtility=True) if child.name not in TABLES])
    requirePar(copy.opex("opexec_targets"), "op").val = ""
    requirePar(copy.opex("execute_save"), "active").val = False


def python(dat: DAT) -> bool:
    return str(requirePar(dat, "file").eval()).endswith(".py")


def wheelPath(dat: DAT) -> str:
    """The file of `dat` as a path of the wheel (`midimap/...`)."""
    return Path(str(requirePar(dat, "file").eval())).resolve().relative_to(ROOT.parent).as_posix()


def package(copy: COMP, loaded: list[str]) -> None:
    """The zip of the wheel's TouchDesigner files but the pages the DATs hold (`loaded`, `bundle.packed`), in the VFS
    of `copy`, and the Text DAT that registers its importer (`local/modules`, found by any DAT inside `copy`)."""
    copy.vfs.addByteArray(archive(packed(loaded, ROOT), ROOT), ZIP)
    local = copy.create(td.baseCOMP, "local").asType(td.COMP)
    dat = local.create(td.baseCOMP, "modules").asType(td.COMP).create(td.textDAT, IMPORTER).asType(td.textDAT)
    requirePar(dat, "language").val = "python"
    register = f"\n\ninstall(bytes(me.parent(3).vfs[{ZIP!r}].byteArray), {PRIVATE!r})\n"
    dat.text = Path(importer.__file__).read_text(encoding="utf-8") + register


def detach(dat: DAT) -> None:
    """Sync off first (a text written to a synced DAT is written to its file), then the text embedded: a Python
    file renamed to the private package."""
    code = python(dat)
    sync = requirePar(dat, "syncfile")
    sync.val = False
    if sync.eval():
        raise RuntimeError(f"{dat.path} is still synced")
    clear(requirePar(dat, "file"))
    if code:
        dat.text = embedded(dat.text)


def save(copy: COMP, path: Path) -> Path:
    """Saves `copy` to `path` with its project save hook on again."""
    requirePar(copy.opex("execute_save"), "active").val = True
    path.parent.mkdir(parents=True, exist_ok=True)
    copy.save(str(path))
    return path


def discard(copy: COMP) -> None:
    """Destroys the copy and its stage; drops the importer the copy registered in this session."""
    copy.parent().destroy()
    importer.uninstall(PRIVATE)
