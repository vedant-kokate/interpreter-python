from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class NativeFunction:
    """A function that Lox code can call but that is written in Python."""

    arity: int
    function: Callable

    def call(self, arguments):
        return self.function(*arguments)

    def __str__(self):
        return "<native fn>"


def clock():
    """Return whole seconds since the epoch, as a float like all Lox numbers."""
    return float(int(time.time()))


NATIVE_FUNCTIONS = {
    "clock": NativeFunction(0, clock),
}
