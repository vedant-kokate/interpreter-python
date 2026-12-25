from __future__ import annotations

from dataclasses import dataclass
from typing import Union


@dataclass
class Literal:
    value: str | float | bool | None


@dataclass
class Grouping:
    expression: Expr


Expr = Union[Literal, Grouping]


def to_string(expr):
    """Format a syntax tree the way the book's AstPrinter does."""
    if isinstance(expr, Literal):
        if expr.value is None:
            return "nil"
        if isinstance(expr.value, bool):
            return "true" if expr.value else "false"
        return str(expr.value)
    if isinstance(expr, Grouping):
        return f"(group {to_string(expr.expression)})"

    raise TypeError(f"Unknown expression: {expr!r}")
