"""Protocol of the map UI: the typed dicts against `midi/mapper/spec/protocol.json`, edit previews and the bindings
table. The vectors (`midi/mapper/spec/vectors`) are shared with the web port."""
from __future__ import annotations

import json
from types import NoneType, UnionType
from typing import Any, Literal, get_args, get_origin, get_type_hints, is_typeddict

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.core import protocol
from littlelib.midi.mapper.core.preview import changes
from littlelib.midi.mapper.core.rows import Row
from littlelib.midi.mapper.core.snapshot import bindingCells, bound
from mapper_helpers import MAPPER, binding, vectors

SCHEMA: dict[str, Any] = json.loads((MAPPER / "spec" / "protocol.json").read_text(encoding="utf-8"))["$defs"]
PLAIN = {str: "string", int: "integer", float: "number", bool: "boolean"}
UNIONS = {"ToPage": protocol.ToPage, "ToHost": protocol.ToHost, "Edit": protocol.Edit}


def schema(kind: Any, named: bool = True) -> dict[str, Any]:
    """The fragment of the schema a Python type stands for. `named`: a union of `UNIONS` is a reference."""
    alias = next((name for name, union in UNIONS.items() if union == kind), None)
    if is_typeddict(kind) or (alias and named):
        return {"$ref": f"#/$defs/{alias or kind.__name__}"}
    origin, args = get_origin(kind), get_args(kind)
    if origin is Literal:
        return {"const": args[0]} if len(args) == 1 else {"enum": list(args)}
    if origin is list:
        return {"type": "array", "items": schema(args[0])}
    if origin is dict:
        return {"type": "object", "additionalProperties": schema(args[1])}
    if origin is UnionType and NoneType in args:
        return {"type": [PLAIN[next(arg for arg in args if arg is not NoneType)], "null"]}
    if origin is UnionType:
        return {"oneOf": [schema(arg) for arg in args]}
    return {"type": PLAIN[kind]}


@pytest.mark.parametrize("name", SCHEMA)
def test_the_schema_and_the_typed_dicts_agree(name: str) -> None:
    entry = {key: value for key, value in SCHEMA[name].items() if key != "description"}
    if name in UNIONS:
        assert entry == schema(UNIONS[name], named=False)
        return
    record = getattr(protocol, name)
    hints = get_type_hints(record)
    properties = {key: schema(hint) for key, hint in hints.items()}
    required = [key for key in hints if key in record.__required_keys__]
    assert entry == {"type": "object", "properties": properties, "required": required, "additionalProperties": False}


def test_every_typed_dict_is_in_the_schema() -> None:
    records = {name for name, value in vars(protocol).items() if is_typeddict(value)}
    assert records | set(UNIONS) == set(SCHEMA)


@pytest.mark.parametrize("case", vectors("messages"))
def test_message_examples_have_the_keys_of_their_typed_dict(case: dict[str, Any]) -> None:
    message = case["message"]
    union = get_args(protocol.ToPage if case["to"] == "page" else protocol.ToHost)
    kinds = [kind for kind in union if get_args(get_type_hints(kind)["type"]) == (message["type"],)]
    assert [set(get_type_hints(kind)) for kind in kinds] == [set(message)]


def test_an_edit_inside_a_preview_has_the_keys_of_its_typed_dict() -> None:
    previews = [case["message"]["edit"] for case in vectors("messages") if case["message"]["type"] == "preview"]
    kinds = {get_args(get_type_hints(kind)["type"])[0]: kind for kind in get_args(protocol.Edit)}
    assert [set(get_type_hints(kinds[edit["type"]])) for edit in previews] == [set(edit) for edit in previews]


@pytest.mark.parametrize("case", vectors("preview"))
def test_a_preview_lists_the_controls_an_edit_changes(case: dict[str, Any]) -> None:
    before = [(Row(*cells), auto) for cells, auto in case["before"]]
    after = [(Row(*cells), auto) for cells, auto in case["after"]]
    assert changes(before, after) == case["changes"]


@pytest.mark.parametrize("case", vectors("bindings"))
def test_bindings_message_types_the_cells(case: dict[str, Any]) -> None:
    message = case["message"]
    assert bound(case["cells"], message["unsorted"], message["restorable"], message["unpinnable"]) == message


def test_binding_cells_list_the_first_binding_of_each_control_page_by_page() -> None:
    first = [binding("k1", "a:X", color="ff8000", group="a"), binding("k1", "a:Y")]
    second = [binding("b1", "a:On", group="g", auto=True)]
    assert bindingCells([first, [], second]) == [
        ["page", "control", "target", "label", "color", "group", "auto"],
        ["1", "k1", "a:X", "a:X", "ff8000", "a", ""],
        ["3", "b1", "a:On", "a:On", "0050ff", "g", "1"]]
    assert bound([], [], [], []) == {"type": "bindings", "bindings": [], "unsorted": [], "restorable": [], "unpinnable": []}
