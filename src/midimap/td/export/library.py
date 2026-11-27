"""Pars of the export copy (`build.py`) that name files beside `midimap.tox`, and their clearing."""
from __future__ import annotations

import midimap.td.base.td as td
from midimap.td.base.params import setIfChanged

# Expressions that name files beside `midimap.tox`: file pars of synced DATs, `externaltox` of `panel`, the
# `Profile` default.
FILE_EXPRESSION = "fileFolder"


def expressions(copy: COMP) -> list[Par]:
    """The pars of `copy` and its operators whose expression or default expression names a file of midimap, in any
    mode: a constant par keeps its expression text."""
    return [par for operator in [copy, *copy.findChildren()] for par in operator.pars("*")
            if FILE_EXPRESSION in f"{par.expr or ''} {par.defaultExpr if par.isCustom else ''}"]


def clear(par: Par) -> None:
    """An empty constant without expression; a custom par also without default expression."""
    for name, value in (("expr", ""), ("mode", td.ParMode.CONSTANT), ("val", "")):
        setIfChanged(par, name, value)
    for name, value in (("defaultExpr", ""), ("defaultMode", td.ParMode.CONSTANT), ("default", "")):
        if par.isCustom:
            setIfChanged(par, name, value)
