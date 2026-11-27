"""The ports of the mapper in memory (`core/memory.py`, `core/registry.py`): the store, the preset files, the undo stack,
and the targets and their operators."""
from __future__ import annotations

from typing import TYPE_CHECKING

from littlelib.midi.mapper.core.memory import MemoryFiles, MemoryHistory, MemoryStore
from littlelib.midi.mapper.core.params import Param
from littlelib.midi.mapper.core.registry import Registry

if TYPE_CHECKING:
    from littlelib.midi.mapper.core.ports import Owners, Targets
    from littlelib.midi.mapper.core.storage import Files, History, Store


def test_the_store_keeps_a_copy_of_the_map_table_and_its_toggles_are_off_by_default() -> None:
    cells = [["control", "target"], ["k1", "a:X"]]
    store: Store = MemoryStore(cells, Changemarks=True)
    cells[1][1] = "a:Y"
    assert (store.cells(), store.page, store.layer, store.preset) == ([["control", "target"], ["k1", "a:X"]], 1, 1, "")
    store.fill([])
    assert (store.cells(), store.flag("Changemarks"), store.flag("Followselection")) == ([], True, False)


def test_preset_files_are_texts_by_file_name_and_a_missing_one_reads_as_none() -> None:
    memory = MemoryFiles()
    files: Files = memory
    files.write("intro", ("map", None))
    assert (files.read("intro"), files.names()) == (("map", None), ["intro.map.tsv"])
    files.write("intro", (None, "values"))
    files.move("intro", "outro")
    assert (files.read("intro"), files.read("outro")) == ((None, None), ("map", "values"))
    files.remove("outro")
    assert memory.texts == {}


def test_an_undo_and_a_redo_restore_a_step_and_a_new_step_clears_what_was_undone() -> None:
    calls: list[tuple[str, bool]] = []
    memory = MemoryHistory()
    history: History = memory
    history.record("one", lambda isUndo: calls.append(("one", isUndo)))
    memory.undo()
    memory.redo()
    memory.undo()
    history.record("two", lambda isUndo: calls.append(("two", isUndo)))
    assert (calls, [name for name, _ in memory.steps], memory.undone) == (
        [("one", True), ("one", False), ("one", True)], ["two"], [])
    memory.alive = False
    assert not history.live()


def test_a_target_keeps_its_handle_across_a_rename_of_its_owner_and_is_gone_with_it() -> None:
    registry = Registry()
    targets: Targets = registry
    noise = registry.add("noise1", {"Amp": 0.5, "Seed": 1.0})
    found = targets.find(["noise1:Amp", "noise1:Gone", "geo1:Tx", "noise1:Seed"])
    assert list(found) == ["noise1:Amp", "noise1:Seed"]
    noise.path = "noise2"
    assert targets.names(found.values()) == ["noise2:Amp", "noise2:Seed"]
    del noise.pars["Seed"]
    registry.owners.remove(noise)
    assert (targets.names(found.values()), targets.valid(found["noise1:Amp"])) == ([None, None], False)


def test_a_target_is_described_read_and_written_as_a_par_of_its_style() -> None:
    registry = Registry()
    owner = registry.add("a", {"X": 0.0, "Mode": 0.0, "On": 0.0, "Go": 0.0, "Text": 0.0})
    shapes = {"Mode": Param("", "Mode", "menu", 0.0, 2.0, ("a", "b", "c")), "On": Param("", "On", "toggle"),
              "Go": Param("", "", "pulse"), "Text": None}
    for name, shape in shapes.items():
        owner.pars[name].shape = shape
    found = registry.find([f"a:{name}" for name in owner.pars])
    assert registry.describe("a:X", found["a:X"]) == Param("a:X", "X", "float")
    assert (registry.describe("a:Go", found["a:Go"]), registry.describe("a:Text", found["a:Text"])) == (
        Param("a:Go", "Go", "pulse"), None)
    for name, value in (("a:X", 0.25), ("a:Mode", 1.7), ("a:On", 0.4), ("a:Go", 1.0)):
        assert registry.write(found[name], value)
    assert [registry.read(found[f"a:{name}"]) for name in ("X", "Mode", "On", "Go")] == [0.25, 1.0, 1.0, 0.0]
    owner.pars["X"].driven = True
    assert (registry.write(found["a:X"], 0.9), registry.writable(found["a:X"]), owner.pars["X"].value) == (
        False, False, 0.25)


def test_an_operator_offers_its_free_pars_in_order_and_the_mapper_offers_none() -> None:
    registry = Registry()
    owners: Owners = registry
    geo = registry.add("geo1", {"Tx": 0.0, "Ty": 0.0, "Tz": 0.0})
    mapper = registry.add("mapper", {"Page": 1.0}, inside=True)
    geo.pars["Ty"].offered = False
    geo.pars["Tz"].driven = True
    assert (list(owners.offers(geo)), owners.offers(mapper)) == (["geo1:Tx"], {})
    assert owners.present(geo) == frozenset({"geo1:Tx", "geo1:Ty", "geo1:Tz"})
    assert (owners.owner("geo1"), owners.owner("mapper"), owners.owner("gone")) == (geo, None, None)
    assert (owners.inside(mapper.pars["Page"]), owners.inside(geo.pars["Tx"])) == (True, False)
    assert sorted(["geo1:Tz", "geo1:Tx"], key=lambda name: owners.order(geo.pars[name[5:]])) == ["geo1:Tx", "geo1:Tz"]
    registry.selected = geo
    registry.owners.remove(geo)
    assert (owners.current(), owners.key(geo), owners.key(mapper)) == (geo, None, "mapper")
