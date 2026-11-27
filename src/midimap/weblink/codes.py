"""One-time codes of a claim: issued to the page of a Web Render TOP, redeemed once over its socket, within LIFETIME."""
from __future__ import annotations

import secrets
import time
from collections.abc import Callable

# Seconds a code stays valid: the page answers within a frame or two; a later claim comes with a new code.
LIFETIME = 10.0


class Codes:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        # Code -> the time it expires.
        self._expiries: dict[str, float] = {}

    def issue(self) -> str:
        """A new code; expired ones are dropped."""
        now = self._clock()
        self._expiries = {code: expiry for code, expiry in self._expiries.items() if expiry > now}
        code = secrets.token_urlsafe(16)
        self._expiries[code] = now + LIFETIME
        return code

    def redeem(self, code: str) -> bool:
        """True for a code that was issued, is not used and has not expired; it is used from now on."""
        expiry = self._expiries.pop(code, None)
        return expiry is not None and expiry > self._clock()
