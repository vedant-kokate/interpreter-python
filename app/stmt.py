from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from app.expr import Expr


@dataclass
class Expression:
    expression: Expr


@dataclass
class Print:
    expression: Expr


Stmt = Union[Expression, Print]
