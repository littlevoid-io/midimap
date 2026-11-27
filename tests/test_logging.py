"""The handler of the extension loggers (`base/extension.py`): installed once, also after a module reload."""
from __future__ import annotations

import importlib
import logging
import sys
from collections.abc import Iterator

import pytest  # type: ignore[import-not-found]
from littlelib.midi.mapper.base import extension


@pytest.fixture
def parent() -> Iterator[logging.Logger]:
    """The logger `midimap` without handlers; its handlers, level and `propagate` are restored afterwards."""
    logger = logging.getLogger(extension.LOGGER)
    saved = (logger.handlers[:], logger.level, logger.propagate)
    logger.handlers.clear()
    yield logger
    logger.handlers[:], logger.level, logger.propagate = saved


def test_handler_installed_once(parent: logging.Logger) -> None:
    extension.parentLogger()
    extension.parentLogger()
    importlib.reload(extension).parentLogger()
    assert len(parent.handlers) == 1
    handler = parent.handlers[0]
    assert isinstance(handler, logging.StreamHandler)
    assert handler.stream is sys.stdout
    assert parent.level == logging.INFO
    assert not parent.propagate


@pytest.mark.usefixtures("parent")
def test_info_line_printed_once(capsys: pytest.CaptureFixture[str]) -> None:
    extension.parentLogger()
    extension.parentLogger().getChild("MapperExt").info("midimap.tox written")
    assert capsys.readouterr().out == "midimap.tox written\n"
