"""The base of the mapper extensions and the lookup of an extension on a COMP."""
from __future__ import annotations

import logging
import sys
from typing import TypeVar

import littlelib.midi.mapper.base.td as td
from littlelib.midi.mapper.base.params import ParamManager

T = TypeVar("T")
# Parent of the extension loggers (`midimap.<extension class>`).
LOGGER = "midimap"


def parentLogger() -> logging.Logger:
    """`midimap` at INFO with one handler to stdout. The logger outlives a reinit and a module reload, so a handler
    found on it is kept. Lines stop here: the root logger does not print them again."""
    logger = logging.getLogger(LOGGER)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        logger.addHandler(logging.StreamHandler(sys.stdout))
    return logger


class Extension:
    """`ownerComp`, a logger named after the class, `ParamManager` of the custom pars."""

    def __init__(self, ownerComp: COMP):
        self.ownerComp = ownerComp
        self._logger = parentLogger().getChild(type(self).__name__)
        self._params = ParamManager(ownerComp)

    def onInitTD(self):
        pass

    def onDestroyTD(self):
        pass


def getExtension(owner: OP, kind: type[T]) -> T | None:
    """The extension of `owner` whose class has the name of `kind`: a reload makes new classes."""
    for extension in owner.asType(td.COMP, checkType=True).extensions:
        if extension is not None and type(extension).__name__ == kind.__name__:
            return extension
    return None


def requireExtension(owner: OP, kind: type[T]) -> T:
    """`getExtension` that raises when the extension is missing, as `opex` does for operators."""
    extension = getExtension(owner, kind)
    if extension is None:
        raise LookupError(f"{owner.path} has no extension {kind.__name__}")
    return extension
