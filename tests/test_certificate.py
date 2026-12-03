"""The certificate of the panel server (`panel/certificate.py`) on a temporary folder and stand-ins for npm and the
thread manager: `Secure` follows `Panelsecure` once the files are there, missing files are made first, and without
Node or the web folder the panel stays on http."""
from __future__ import annotations

import logging
from pathlib import Path
from types import SimpleNamespace

import pytest  # type: ignore[import-not-found]

from midimap.td.panel import certificate
from midimap.td.panel.certificate import Certificate


class Manager:
    """Holds the enqueued tasks; a test ends one by its hook."""

    def __init__(self) -> None:
        self.tasks: list[SimpleNamespace] = []

    def TDTask(self, **fields: object) -> SimpleNamespace:
        return SimpleNamespace(**fields)

    def EnqueueTask(self, task: SimpleNamespace) -> None:
        self.tasks.append(task)


@pytest.fixture
def manager(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Manager:
    made = Manager()
    monkeypatch.setattr(certificate, "WEB", tmp_path)
    monkeypatch.setattr(certificate, "FOLDER", tmp_path / "certificate")
    monkeypatch.setattr(certificate, "getThreadManager", lambda: made)
    monkeypatch.setattr(certificate.shutil, "which", lambda name: "npm")
    return made


def write(folder: Path) -> None:
    folder.mkdir()
    for name in ("panel.key", "panel.crt"):
        (folder / name).write_text("pem")


def subject(wanted: bool) -> tuple[Certificate, list[bool]]:
    written: list[bool] = []
    return Certificate(logging.getLogger("test"), lambda: wanted, written.append), written


def test_off_is_written_without_a_task(manager: Manager) -> None:
    made, written = subject(False)
    made.apply()
    assert (written, manager.tasks) == ([False], [])


def test_on_with_the_files_is_written_at_once(manager: Manager, tmp_path: Path) -> None:
    write(tmp_path / "certificate")
    made, written = subject(True)
    made.apply()
    assert (written, manager.tasks) == ([True], [])


def test_missing_files_are_made_by_one_task_then_secure_is_set(manager: Manager, tmp_path: Path) -> None:
    made, written = subject(True)
    made.apply()
    made.apply()
    assert written == []
    assert [task.args for task in manager.tasks] == [(["npm", "run", "certificate"],)]
    write(tmp_path / "certificate")
    manager.tasks[0].SuccessHook()
    assert written == [True]


def test_a_failed_task_leaves_http_and_allows_another(manager: Manager, caplog: pytest.LogCaptureFixture) -> None:
    made, written = subject(True)
    made.apply()
    manager.tasks[0].ExceptHook((RuntimeError, RuntimeError("no network"), None))
    made.apply()
    assert (written, len(manager.tasks)) == ([], 2)
    assert "no network" in caplog.text


def test_without_npm_nothing_runs(manager: Manager, monkeypatch: pytest.MonkeyPatch,
                                  caplog: pytest.LogCaptureFixture) -> None:
    monkeypatch.setattr(certificate.shutil, "which", lambda name: None)
    made, written = subject(True)
    made.apply()
    assert (written, manager.tasks) == ([], [])
    assert "npm is not on the PATH" in caplog.text
