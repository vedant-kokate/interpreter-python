from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Literal:
    value: str | float | bool | None


def to_string(expr):
    """Format a syntax tree the way the book's AstPrinter does."""
    if isinstance(expr, Literal):
        if expr.value is None:
            return "nil"
        if isinstance(expr.value, bool):
            return "true" if expr.value else "false"
        return str(expr.value)

    raise TypeError(f"Unknown expression: {expr!r}")
