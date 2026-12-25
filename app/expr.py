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


@dataclass
class Binary:
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Variable:
    name: Token
    depth: int | None = None  # Set by the resolver.


@dataclass
class Assign:
    name: Token
    value: Expr
    depth: int | None = None  # Set by the resolver.


@dataclass
class Logical:
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Call:
    callee: Expr
    paren: Token
    arguments: list[Expr]


@dataclass
class Get:
    object: Expr
    name: Token


@dataclass
class Set:
    object: Expr
    name: Token
    value: Expr


@dataclass
class This:
    keyword: Token
    depth: int | None = None  # Set by the resolver.


@dataclass
class Super:
    keyword: Token
    method: Token
    depth: int | None = None  # Set by the resolver.


Expr = Union[
    Literal,
    Grouping,
    Unary,
    Binary,
    Variable,
    Assign,
    Logical,
    Call,
    Get,
    Set,
    This,
    Super,
]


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
    if isinstance(expr, (Binary, Logical)):
        left = to_string(expr.left)
        right = to_string(expr.right)
        return f"({expr.operator.lexeme} {left} {right})"
    if isinstance(expr, Variable):
        return expr.name.lexeme
    if isinstance(expr, Assign):
        return f"(= {expr.name.lexeme} {to_string(expr.value)})"
    if isinstance(expr, Call):
        parts = [to_string(part) for part in [expr.callee, *expr.arguments]]
        return f"(call {' '.join(parts)})"
    if isinstance(expr, Get):
        return f"(. {to_string(expr.object)} {expr.name.lexeme})"
    if isinstance(expr, Set):
        target = f"{to_string(expr.object)} {expr.name.lexeme}"
        return f"(= {target} {to_string(expr.value)})"
    if isinstance(expr, This):
        return "this"
    if isinstance(expr, Super):
        return f"(super {expr.method.lexeme})"

    raise TypeError(f"Unknown expression: {expr!r}")
