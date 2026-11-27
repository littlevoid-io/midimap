"""Pars of the export copy (`build.py`) that name files beside the tox of the mapper, and their clearing."""
from __future__ import annotations

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import setIfChanged

# Expressions that name files beside the tox of the mapper: file pars of synced DATs, `externaltox` of `panel`, the
# `Profile` default.
FILE_EXPRESSION = "fileFolder"


def expressions(copy: COMP) -> list[Par]:
    """The pars of `copy` and its operators whose expression or default expression names a file of the mapper, in any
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
