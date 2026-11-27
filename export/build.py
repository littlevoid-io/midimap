"""Export of `midimap.tox` (`docs/export.md`): a copy of the mapper COMP without littlelib and without files. Run in
TouchDesigner: pulse `Exporttox` (`MapperExt.Export`).

The copy is inert: its pars are made neutral (no ports, `Active` and `Panelactive` off, no key) before any of its
operators exists, and the tables it opens ports or files from are emptied before the operators that read them are
copied. The source COMP is only read. `DEFAULTS` come back in the saved file only (`defaults.py`)."""
from __future__ import annotations

from pathlib import Path

import littlelib.midi.mapper.base.td as td
import littlelib.midi.mapper.export.importer as importer
from littlelib.midi.mapper.base.params import requirePar, setIfChanged
from littlelib.midi.mapper.comp.devpars import dropDev
from littlelib.midi.mapper.comp.ports import Ports
from littlelib.midi.mapper.export.bundle import (
    IMPORTER,
    PRIVATE,
    ZIP,
    archive,
    closure,
    embedded,
)
from littlelib.midi.mapper.export.defaults import unset
from littlelib.midi.mapper.export.library import clear, expressions

LIBRARY = Path(__file__).resolve().parents[3]
# The temporary COMP beside the source that holds the copy; `Root` of the copy points at it, so nothing binds.
STAGE = "midimap_export"
NAME = "midimap"
# Pars of the copy before its operators exist: no MIDI port, no server, no key, no files of this project. Empty ports
# are found by name, and `Active` off would release the device found: the generic driver finds none.
NEUTRAL = {"Active": False, "Panelactive": False, "Driver": "generic", "Inport": "", "Outport": "", "Panelkey": "",
           "Mapfile": "", "Profile": "", "Followselection": False, "Pollalways": False, "Preset": ""}
# Pars the saved tox holds at their defaults: on, the default driver (its ports found by name), the panel on, the map
# file of the project that loads it, no key (the first start makes one, `ensureKey`). Each must differ from its
# default in the copy (`unset`).
DEFAULTS = ("Active", "Driver", "Panelactive", "Mapfile", "Panelkey")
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
    package(copy, [dat.text for dat in dats if python(dat)])
    for dat in dats:
        detach(dat)
    for par in expressions(copy):
        clear(par)
    for name in EXTENSION_PARS:
        requirePar(copy, name).val = requirePar(source, name).val
    return copy


def neutralize(copy: COMP, source: COMP) -> None:
    """The custom pars of `source` on `copy`, at their defaults, unbound, then `NEUTRAL`; the parent shortcut, so
    `parent.Mapper` of the copied operators names the copy from their first cook (`webserver`, `webrender`), and the
    operator viewer (the panel). Page `Dev` is removed (`dropDev`). `copy` has no operators yet."""
    for name in ("parentshortcut", "opviewer"):
        requirePar(copy, name).val = requirePar(source, name).val
    copy.viewer = True
    copy.copyParameters(source, custom=True, builtin=False)
    copy.resetPars(includeBuiltin=False)
    dropDev(copy)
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


def package(copy: COMP, sources: list[str]) -> None:
    """The zip of the modules `sources` import, in the VFS of `copy`, and the Text DAT that registers its importer
    (`local/modules`, found by any DAT inside `copy`)."""
    copy.vfs.addByteArray(archive(closure(sources, LIBRARY), LIBRARY), ZIP)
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
