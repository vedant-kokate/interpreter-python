from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from app.expr import Expr
from app.scanner import Token


@dataclass
class Expression:
    expression: Expr


@dataclass
class Print:
    expression: Expr


@dataclass
class Var:
    name: Token
    initializer: Expr | None


@dataclass
class Block:
    statements: list[Stmt]


Stmt = Union[Expression, Print, Var, Block]
