"""The ThreadManager of TouchDesigner (`op.TDResources.ThreadManager`), typed for the calls the mapper makes:
a task run in a worker thread, its hooks called on the main thread (https://docs.derivative.ca/ThreadManager_Ext)."""
from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol, cast

import littlelib.midi.mapper.base.td as td


class ThreadManager(Protocol):
    def TDTask(self, target: Callable, SuccessHook: Callable | None = None, ExceptHook: Callable | None = None,
               args: tuple = (), kwargs: dict | None = None) -> Any: ...

    def EnqueueTask(self, task: Any) -> Any: ...


def getThreadManager() -> ThreadManager:
    # Promoted by TDResources; not in the stubs of TouchDesigner.
    return cast(ThreadManager, getattr(td.op.TDResources, "ThreadManager"))
