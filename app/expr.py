from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from app.scanner import Token


@dataclass
class Literal:
    value: str | float | bool | None


@dataclass
class Grouping:
    expression: Expr


@dataclass
class Unary:
    operator: Token
    right: Expr


Expr = Union[Literal, Grouping, Unary]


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
    if isinstance(expr, Unary):
        return f"({expr.operator.lexeme} {to_string(expr.right)})"

    raise TypeError(f"Unknown expression: {expr!r}")
