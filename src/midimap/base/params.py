"""Custom pars of the mapper COMPs: created once, updated only where an attribute differs (`ParamManager`), and the
par helpers the mapper uses."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any, Literal, overload

ParamType = Literal["Int", "Float", "Toggle", "Pulse", "String", "String[]", "Header", "OP", "COMP", "File", "FileSave",
                    "Folder", "Menu"]

# The `Page.append*` call of each type.
CREATE: dict[ParamType, Callable[[Page, str, str], ParGroup]] = {
    "Int": lambda page, name, label: page.appendInt(name, label=label),
    "Float": lambda page, name, label: page.appendFloat(name, label=label),
    "Toggle": lambda page, name, label: page.appendToggle(name, label=label),
    "Pulse": lambda page, name, label: page.appendPulse(name, label=label),
    "String": lambda page, name, label: page.appendStr(name, label=label),
    "String[]": lambda page, name, label: page.appendStrMenu(name, label=label),
    "Header": lambda page, name, label: page.appendHeader(name, label=label),
    "OP": lambda page, name, label: page.appendOP(name, label=label),
    "COMP": lambda page, name, label: page.appendCOMP(name, label=label),
    "File": lambda page, name, label: page.appendFile(name, label=label),
    "FileSave": lambda page, name, label: page.appendFileSave(name, label=label),
    "Folder": lambda page, name, label: page.appendFolder(name, label=label),
    "Menu": lambda page, name, label: page.appendMenu(name, label=label),
}


def setIfChanged(par: Par, attribute: str, value: Any) -> None:
    """Write a par attribute only when it differs. Every definition write on a clone master (min, default, clamp, ...)
    re-syncs its clones, ~100 ms each, also for an equal value."""
    current = getattr(par, attribute)
    same = list(current) == list(value) if isinstance(value, (list, tuple)) else current == value
    if not same:
        setattr(par, attribute, value)


def requirePar(owner: OP, name: str) -> Par:
    """``owner.par[name]`` that raises when the par is missing, as ``opex`` does for operators."""
    par = owner.par[name]
    if par is None:
        raise AttributeError(f"{owner.path} has no par {name}")
    return par


def sortPage(page: Page, *names: str) -> None:
    """``page.sort`` only when the named pars are not already first in this order (a sort re-syncs clones too)."""
    current = [tuplet[0].tupletName for tuplet in page.parTuplets]
    if current[: len(names)] != list(names):
        page.sort(*names)


def orderPages(current: list[str], first: list[str], last: list[str]) -> list[str]:
    """`first`, the other `current` pages in their order, then `last`; names missing from `current` are dropped.
    Pass the result to ``sortPages`` whole: ``sortCustomPages`` reorders a partial list only within its own slots."""
    middle = [name for name in current if name not in first and name not in last]
    return [name for name in first if name in current] + middle + [name for name in last if name in current]


def sortPages(ownerComp: COMP, *names: str) -> None:
    """``sortCustomPages`` only when the named pages are not already first in this order."""
    current = [page.name for page in ownerComp.customPages]
    if current[: len(names)] != list(names):
        ownerComp.sortCustomPages(*names)


class ParamManager:
    """The custom pars of `ownerComp`: `ensureParameter` creates a par once and applies the given attributes."""

    def __init__(self, ownerComp: COMP) -> None:
        self.ownerComp: COMP = ownerComp

    def ensurePage(self, name: str, setToCurrent: bool = True) -> Page:
        """The custom page `name`, created when missing; with `setToCurrent` the page shown."""
        page = next((current for current in self.ownerComp.customPages if current.name == name), None)
        if page is None:
            page = self.ownerComp.appendCustomPage(name)
        if setToCurrent:
            self.ownerComp.currentPage = page
        return page

    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["Int", "Pulse"], default: Any = None,
                        **kwargs: Any) -> Par[int]: ...
    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["Float"], default: Any = None,
                        **kwargs: Any) -> Par[float]: ...
    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["Toggle"], default: Any = None,
                        **kwargs: Any) -> Par[bool]: ...
    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["String", "String[]", "Header", "File", "FileSave",
                        "Folder"], default: Any = None, **kwargs: Any) -> Par[str]: ...
    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["OP"], default: Any = None,
                        **kwargs: Any) -> Par[OP]: ...
    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["COMP"], default: Any = None,
                        **kwargs: Any) -> Par[COMP]: ...
    @overload
    def ensureParameter(self, page: Page, name: str, type: Literal["Menu"], default: Any = None,
                        **kwargs: Any) -> Par[Any]: ...

    def ensureParameter(self, page: Page, name: str, type: ParamType, default: Any = None, **kwargs: Any) -> Par[Any]:
        """The par `name` on `page`, created with `default` (also `defaultExpr`, `defaultBindExpr`) as its default and
        value when missing, else left at its value. A par of that name on another page is made again on `page`. Every
        other keyword (label, normMin, help, ...) is a par attribute, written where it differs (`setIfChanged`)."""
        label = kwargs.pop("label", name)
        defaults = {"default": ("val", default), "defaultExpr": ("expr", kwargs.pop("defaultExpr", None)),
                    "defaultBindExpr": ("bindExpr", kwargs.pop("defaultBindExpr", None))}
        par = getattr(self.ownerComp.par, name, None)
        if par is not None and par.page.name != page.name:
            par.destroy()
            par = None
        if par is None:
            par = self._create(page, name, type, label, defaults)
        setIfChanged(par, "label", label)
        for key, value in kwargs.items():
            setIfChanged(par, key, value)
        return par

    def _create(self, page: Page, name: str, type: ParamType, label: str,
                defaults: dict[str, tuple[str, Any]]) -> Par:
        """A new par of `type`; each given default is also its current value (`val`, `expr`, `bindExpr`)."""
        par: Par = CREATE[type](page, name, label)[0]
        for attribute, (current, value) in defaults.items():
            if value is not None:
                setattr(par, attribute, value)
                setattr(par, current, value)
        return par
